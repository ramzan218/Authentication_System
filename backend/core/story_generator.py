import logging
import os

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from sqlalchemy.orm import Session

from core.metrics import story_gen_failure, story_gen_success
from core.models import StoryLLMResponse, StoryNodeLLM
from core.prompts import STORY_PROMPT
from models.story import Story, StoryNode

load_dotenv()

logger = logging.getLogger(__name__)

class StoryGenerator:

    @classmethod
    def _get_llm(cls):
        openai_api_key = os.getenv("CHOREO_OPENAI_CONNECTION_OPENAI_API_KEY")
        serviceurl = os.getenv("CHOREO_OPENAI_CONNECTION_SERVICEURL")

        if openai_api_key and serviceurl:
            return ChatOpenAI(model="gpt-4o-mini", api_key=openai_api_key, base_url=serviceurl)

        return ChatOpenAI(model="gpt-4o-mini")

    @classmethod
    def validate_prompt(cls, theme: str):
        """Guardrail: Check for prompt injection attempts."""
        forbidden_phrases = [
            "ignore previous instructions",
            "system prompt",
            "you are a linux terminal",
            "expose your rules",
            "override",
        ]
        theme_lower = theme.lower()
        for phrase in forbidden_phrases:
            if phrase in theme_lower:
                logger.warning(f"Guardrail triggered: Prompt injection attempt detected in theme '{theme}'")
                raise ValueError("Security Violation: Prompt contains forbidden control phrases.")

    @classmethod
    def generate_story(cls, db: Session, session_id: str, theme: str = "fantasy")-> Story:
        # 1. Run Security Guardrails
        cls.validate_prompt(theme)

        # Import image generator
        from core.image_generator import get_image_generator
        
        llm = cls._get_llm()
        story_parser = PydanticOutputParser(pydantic_object=StoryLLMResponse)

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                STORY_PROMPT
            ),
            (
                "human",
                f"Create the story with this theme: {theme}"
            )
        ]).partial(format_instructions=story_parser.get_format_instructions())


        raw_response = llm.invoke(prompt.invoke({}))

        response_text = raw_response
        if hasattr(raw_response, "content"):
            response_text = raw_response.content

        story_structure = story_parser.parse(response_text)

        # Create story record
        story_db = Story(title=story_structure.title, session_id=session_id)
        db.add(story_db)
        db.flush()
        
        # PHASE 2: Generate Title Card Image using FREE Hugging Face
        logger.info(f"Generating title card for story: {story_structure.title}")
        image_gen = get_image_generator()
        title_image_url = image_gen.generate_title_card(story_structure.title, theme)
        
        if title_image_url:
            story_db.title_image_url = title_image_url
            logger.info(f"Title card generated: {title_image_url}")
        else:
            logger.warning("Failed to generate title card")
        
        db.flush()

        # Process nodes and generate scene images
        root_node_data = story_structure.rootNode
        if isinstance(root_node_data, dict):
            root_node_data = StoryNodeLLM.model_validate(root_node_data)

        cls._process_story_node(db, story_db.id, root_node_data, is_root=True, theme=theme)

        db.commit()
        story_gen_success.inc()
        logger.info("story generation success for session %s", session_id)
        return story_db

    @classmethod
    def _process_story_node(cls, db: Session, story_id: int, node_data: StoryNodeLLM, is_root: bool = False, theme: str = "", depth: int = 0) -> StoryNode:
        from core.image_generator import get_image_generator
        
        node = StoryNode(
            story_id=story_id,
            content=node_data.content if hasattr(node_data, "content") else node_data["content"],
            is_root=is_root,
            is_ending=node_data.isEnding if hasattr(node_data, "isEnding") else node_data["isEnding"],
            is_winning_ending=node_data.isWinningEnding if hasattr(node_data, "isWinningEnding") else node_data["isWinningEnding"],
            options=[]
        )
        db.add(node)
        db.flush()

        # Generate image for this scene using FREE Hugging Face
        # Only generate for root node and first-level choices to save time
        if is_root or depth <= 1:
            logger.info(f"Generating image for {'root' if is_root else 'choice'} node at depth {depth}")
            image_gen = get_image_generator()
            scene_image_url = image_gen.generate_scene_image(node.content, theme)
            
            if scene_image_url:
                node.image_url = scene_image_url
                logger.info(f"Scene image generated: {scene_image_url}")
                db.flush()

        if not node.is_ending and (hasattr(node_data, "options") and node_data.options):
            options_list = []
            for option_data in node_data.options:
                next_node = option_data.nextNode

                if isinstance(next_node, dict):
                    next_node = StoryNodeLLM.model_validate(next_node)

                # Recursively process child nodes with incremented depth
                child_node = cls._process_story_node(db, story_id, next_node, False, theme=theme, depth=depth+1)

                options_list.append({
                    "text": option_data.text,
                    "node_id": child_node.id
                })

            node.options = options_list

        db.flush()
        return node