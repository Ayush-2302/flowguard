import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { resetPassword as apiResetPassword } from '../api/authApi';
import {
  Modal,
  ModalHeader,
  ModalContent,
  Button,
  FormField,
  Input,
  Alert,
  Tabs,
  TabList,
  TabTrigger,
  toast,
} from './ui';

export function AuthModal() {
  const {
    authModalOpen,
    setAuthModalOpen,
    modalMode,
    setModalMode,
    login,
    register,
  } = useAuth();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!authModalOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (modalMode === 'reset-password') {
      if (password.length < 4) {
        setError('New password must be at least 4 characters long.');
        return;
      }
      if (password !== confirmPassword) {
        setError('New passwords do not match. Please verify and try again.');
        return;
      }

      setSubmitting(true);
      try {
        const res = await apiResetPassword(username.trim(), email.trim() || null, password);
        toast.success(res.message || 'Password reset successfully! Please sign in.');
        setPassword('');
        setConfirmPassword('');
        setModalMode('login');
      } catch (err) {
        const msg = err.message || 'Password reset failed';
        setError(msg);
        toast.error(msg);
      } finally {
        setSubmitting(false);
      }
      return;
    }

    setSubmitting(true);
    try {
      if (modalMode === 'login') {
        await login(username, password);
        toast.success(`Welcome back, ${username}!`);
      } else {
        await register(username, password, email || null);
        toast.success('Registration successful. Welcome to FlowGuard!');
      }
      setUsername('');
      setPassword('');
      setConfirmPassword('');
      setEmail('');
    } catch (err) {
      const msg = err.message || 'Authentication failed';
      setError(msg);
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const titles = {
    login: 'Sign In to FlowGuard',
    register: 'Create an Account',
    'reset-password': 'Reset Your Password',
  };

  const descriptions = {
    login: 'Authenticate to access your private documents & knowledge base',
    register: 'Register to upload, manage, and query your private documents',
    'reset-password': 'Contact an administrator to verify your identity and reset your password.',
  };

  return (
    <Modal open={authModalOpen} onClose={() => setAuthModalOpen(false)} maxWidth="max-w-md">
      <ModalHeader
        title={titles[modalMode] || 'Authentication'}
        description={descriptions[modalMode] || ''}
        onClose={() => setAuthModalOpen(false)}
      />

      {modalMode !== 'reset-password' ? (
        <div className="px-6 pt-3">
          <Tabs value={modalMode} onChange={(val) => { setModalMode(val); setError(''); }}>
            <TabList variant="pills" className="w-full">
              <TabTrigger value="login" variant="pills" className="flex-1">
                Sign In
              </TabTrigger>
              <TabTrigger value="register" variant="pills" className="flex-1">
                Register New User
              </TabTrigger>
            </TabList>
          </Tabs>
        </div>
      ) : (
        <div className="px-6 pt-3 flex items-center justify-between text-xs text-text-muted">
          <span>Password Recovery</span>
          <button
            type="button"
            onClick={() => { setModalMode('login'); setError(''); }}
            className="text-primary hover:underline font-medium"
          >
            ← Back to Sign In
          </button>
        </div>
      )}

      <ModalContent className="pt-2">
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <Alert variant="danger" onDismiss={() => setError('')}>
              {error}
            </Alert>
          )}

          <FormField label="Username" required>
            <Input
              type="text"
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. alice or developer"
              autoFocus
            />
          </FormField>

          {modalMode === 'register' && (
            <FormField label="Email Address" hint="Optional account contact email.">
              <Input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alice@example.com"
              />
            </FormField>
          )}

          {modalMode === 'reset-password' && (
            <FormField
              label="Registered Email"
              hint="Required if an email was provided during registration."
            >
              <Input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alice@example.com"
              />
            </FormField>
          )}

          <FormField
            label={modalMode === 'reset-password' ? 'New Password' : 'Password'}
            required
            hint={modalMode === 'reset-password' ? 'At least 4 characters.' : undefined}
          >
            <Input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          </FormField>

          {modalMode === 'login' && (
            <div className="flex justify-end -mt-2">
              <button
                type="button"
                onClick={() => {
                  toast.info('Contact your workspace administrator for password recovery.');
                  setError('');
                  setPassword('');
                  setConfirmPassword('');
                }}
                className="text-xs text-primary hover:underline font-medium cursor-pointer"
              >
                Forgot password?
              </button>
            </div>
          )}

          {modalMode === 'reset-password' && (
            <FormField label="Confirm New Password" required>
              <Input
                type="password"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="••••••••"
              />
            </FormField>
          )}

          <div className="pt-2 space-y-2">
            <Button
              type="submit"
              variant="primary"
              size="lg"
              loading={submitting}
              className="w-full font-semibold"
            >
              {modalMode === 'login'
                ? 'Sign In'
                : modalMode === 'register'
                ? 'Create Account & Sign In'
                : 'Reset Password'}
            </Button>

            {modalMode === 'reset-password' && (
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={() => {
                  setModalMode('login');
                  setError('');
                }}
                className="w-full text-text-muted"
              >
                Cancel and return to Sign In
              </Button>
            )}
          </div>
        </form>
      </ModalContent>
    </Modal>
  );
}

export default AuthModal;
