import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { changePassword as apiChangePassword } from '../api/authApi';
import {
  Modal,
  ModalHeader,
  ModalContent,
  Button,
  FormField,
  Input,
  Alert,
  toast,
} from './ui';

export function ChangePasswordModal() {
  const {
    user,
    changePasswordModalOpen,
    setChangePasswordModalOpen,
  } = useAuth();

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!changePasswordModalOpen) return null;

  const handleClose = () => {
    setChangePasswordModalOpen(false);
    setCurrentPassword('');
    setNewPassword('');
    setConfirmPassword('');
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (newPassword.length < 4) {
      setError('New password must be at least 4 characters long.');
      return;
    }

    if (newPassword !== confirmPassword) {
      setError('New passwords do not match. Please verify and try again.');
      return;
    }

    setSubmitting(true);
    try {
      const res = await apiChangePassword(currentPassword, newPassword);
      toast.success(res.message || 'Password changed successfully!');
      handleClose();
    } catch (err) {
      const msg = err.message || 'Failed to change password';
      setError(msg);
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Modal open={changePasswordModalOpen} onClose={handleClose} maxWidth="max-w-md">
      <ModalHeader
        title="Change Password"
        description={`Update account password for ${user?.username || 'current user'}`}
        onClose={handleClose}
      />

      <ModalContent className="pt-2">
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <Alert variant="danger" onDismiss={() => setError('')}>
              {error}
            </Alert>
          )}

          <FormField label="Current Password" required>
            <Input
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              placeholder="••••••••"
              autoFocus
            />
          </FormField>

          <FormField label="New Password" required hint="At least 4 characters.">
            <Input
              type="password"
              required
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="••••••••"
            />
          </FormField>

          <FormField label="Confirm New Password" required>
            <Input
              type="password"
              required
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              placeholder="••••••••"
            />
          </FormField>

          <div className="pt-2 flex items-center justify-end gap-2">
            <Button
              type="button"
              variant="secondary"
              onClick={handleClose}
              disabled={submitting}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="primary"
              loading={submitting}
            >
              Update Password
            </Button>
          </div>
        </form>
      </ModalContent>
    </Modal>
  );
}

export default ChangePasswordModal;
