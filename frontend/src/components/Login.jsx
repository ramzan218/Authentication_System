import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { API_BASE_URL, storeAuthToken, validateEmail, validatePassword, handleApiError } from '../security';
import './Login.css';

function Login() {
    const navigate = useNavigate();
    const [isLogin, setIsLogin] = useState(true);
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [mfaToken, setMfaToken] = useState('');
    const [showMfa, setShowMfa] = useState(false);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const [passwordErrors, setPasswordErrors] = useState([]);

    const handlePasswordChange = (value) => {
        setPassword(value);
        if (!isLogin) {
            const validation = validatePassword(value);
            setPasswordErrors(validation.errors);
        }
    };

    const handleRegister = async (e) => {
        e.preventDefault();
        setError('');
        setPasswordErrors([]);

        // Validation
        if (!validateEmail(email)) {
            setError('Please enter a valid email address');
            return;
        }

        if (password !== confirmPassword) {
            setError('Passwords do not match');
            return;
        }

        const passwordValidation = validatePassword(password);
        if (!passwordValidation.isValid) {
            setPasswordErrors(passwordValidation.errors);
            return;
        }

        setLoading(true);

        try {
            await axios.post(`${API_BASE_URL}/auth/register`, {
                email: email.toLowerCase().trim(),
                password: password
            });

            // Auto-login after registration
            handleLogin(e, true);
        } catch (err) {
            setError(handleApiError(err));
            setLoading(false);
        }
    };

    const handleLogin = async (e, skipPreventDefault = false) => {
        if (!skipPreventDefault) {
            e.preventDefault();
        }
        setError('');

        if (!validateEmail(email)) {
            setError('Please enter a valid email address');
            return;
        }

        if (!password) {
            setError('Please enter your password');
            return;
        }

        setLoading(true);

        try {
            const payload = {
                email: email.toLowerCase().trim(),
                password: password
            };

            if (showMfa && mfaToken) {
                payload.mfa_token = mfaToken;
            }

            const response = await axios.post(`${API_BASE_URL}/auth/login`, payload);

            // Store token
            if (response.data.access_token) {
                storeAuthToken(response.data.access_token, response.data.token_type);
                navigate('/');
            }
        } catch (err) {
            if (err.response?.status === 403 && err.response?.data?.detail?.includes('MFA')) {
                setShowMfa(true);
                setError('Please enter your MFA code');
            } else {
                setError(handleApiError(err));
            }
            setLoading(false);
        }
    };

    const toggleMode = () => {
        setIsLogin(!isLogin);
        setError('');
        setPasswordErrors([]);
        setShowMfa(false);
        setMfaToken('');
        setPassword('');
        setConfirmPassword('');
    };

    return (
        <div className="login-container">
            <div className="login-card">
                <h2>{isLogin ? 'Login' : 'Register'}</h2>

                <form onSubmit={isLogin ? handleLogin : handleRegister}>
                    <div className="form-group">
                        <label htmlFor="email">Email</label>
                        <input
                            id="email"
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="Enter your email"
                            required
                            disabled={loading}
                            autoComplete="email"
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="password">Password</label>
                        <input
                            id="password"
                            type="password"
                            value={password}
                            onChange={(e) => handlePasswordChange(e.target.value)}
                            placeholder="Enter your password"
                            required
                            disabled={loading}
                            autoComplete={isLogin ? "current-password" : "new-password"}
                        />
                        {!isLogin && passwordErrors.length > 0 && (
                            <div className="password-requirements">
                                <p className="requirements-title">Password must:</p>
                                <ul>
                                    {passwordErrors.map((err, index) => (
                                        <li key={index} className="error-text">{err}</li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </div>

                    {!isLogin && (
                        <div className="form-group">
                            <label htmlFor="confirmPassword">Confirm Password</label>
                            <input
                                id="confirmPassword"
                                type="password"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                placeholder="Confirm your password"
                                required
                                disabled={loading}
                                autoComplete="new-password"
                            />
                        </div>
                    )}

                    {showMfa && (
                        <div className="form-group">
                            <label htmlFor="mfaToken">MFA Code</label>
                            <input
                                id="mfaToken"
                                type="text"
                                value={mfaToken}
                                onChange={(e) => setMfaToken(e.target.value)}
                                placeholder="Enter your 6-digit code"
                                required
                                disabled={loading}
                                maxLength={6}
                                pattern="[0-9]{6}"
                            />
                        </div>
                    )}

                    {error && (
                        <div className="error-message">
                            <p>{error}</p>
                        </div>
                    )}

                    <button type="submit" className="submit-btn" disabled={loading}>
                        {loading ? 'Processing...' : (isLogin ? 'Login' : 'Register')}
                    </button>
                </form>

                <div className="toggle-mode">
                    <p>
                        {isLogin ? "Don't have an account? " : "Already have an account? "}
                        <button type="button" onClick={toggleMode} className="link-btn" disabled={loading}>
                            {isLogin ? 'Register' : 'Login'}
                        </button>
                    </p>
                </div>
            </div>
        </div>
    );
}

export default Login;

