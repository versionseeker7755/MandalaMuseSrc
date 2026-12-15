import React, { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { API } from '../App';
import { CircleDot, Lock, ArrowLeft } from 'lucide-react';

const ResetPassword = () => {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token') || '';
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (password.length < 8) {
      setError('Use at least 8 characters.');
      return;
    }
    if (password !== confirm) {
      setError("The two passwords don't match.");
      return;
    }
    setIsLoading(true);
    try {
      const res = await fetch(`${API}/auth/reset-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token, password }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const detail = typeof data.detail === 'string' ? data.detail : 'This reset link is invalid or has expired.';
        throw new Error(detail);
      }
      setDone(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-6 relative">
      <Link
        to="/login"
        className="absolute top-6 left-6 flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
      >
        <ArrowLeft className="w-5 h-5" />
        <span>Back to sign in</span>
      </Link>

      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
        <div className="glass-card p-10">
          <div className="flex items-center justify-center gap-2 mb-8">
            <CircleDot className="w-8 h-8 text-primary" />
            <span className="font-heading text-2xl">MandalaMuse</span>
          </div>

          <h1 className="font-heading text-3xl text-center mb-8">Choose a New Password</h1>

          {!token ? (
            <p className="text-center text-muted-foreground">
              This link is missing its reset code.{' '}
              <Link to="/forgot-password" className="text-primary hover:underline">Request a new link</Link>.
            </p>
          ) : done ? (
            <div className="text-center space-y-6" data-testid="reset-done">
              <p className="text-muted-foreground">Your password has been updated.</p>
              <Link to="/login">
                <Button className="w-full rounded-full py-6">Sign In</Button>
              </Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="password">New password</Label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
                  <Input
                    id="password"
                    type="password"
                    autoComplete="new-password"
                    placeholder="At least 8 characters"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="pl-10"
                    data-testid="reset-password-input"
                    required
                  />
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="confirm">Confirm new password</Label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
                  <Input
                    id="confirm"
                    type="password"
                    autoComplete="new-password"
                    value={confirm}
                    onChange={(e) => setConfirm(e.target.value)}
                    className="pl-10"
                    data-testid="reset-confirm-input"
                    required
                  />
                </div>
              </div>
              <Button type="submit" className="w-full rounded-full py-6" disabled={isLoading} data-testid="reset-submit-btn">
                {isLoading ? 'Saving...' : 'Save New Password'}
              </Button>
              {error && (
                <p className="text-destructive text-sm text-center">
                  {error}{' '}
                  {/expired|invalid/i.test(error) && (
                    <Link to="/forgot-password" className="text-primary hover:underline">Request a new link</Link>
                  )}
                </p>
              )}
            </form>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default ResetPassword;
