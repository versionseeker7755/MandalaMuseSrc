import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { API } from '../App';
import { CircleDot, Mail, ArrowLeft } from 'lucide-react';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    try {
      const res = await fetch(`${API}/auth/forgot-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || 'Something went wrong. Please try again.');
      setSent(true);
    } catch (err) {
      setError(typeof err.message === 'string' ? err.message : 'Something went wrong. Please try again.');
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

          <h1 className="font-heading text-3xl text-center mb-2">Reset Your Password</h1>

          {sent ? (
            <div className="text-center space-y-6" data-testid="forgot-sent">
              <p className="text-muted-foreground">
                If an account exists for <span className="text-foreground">{email}</span>, we've sent a link to reset
                your password. The link works for one hour. Check your spam folder if it doesn't arrive.
              </p>
              <Link to="/login" className="text-primary hover:underline">Back to sign in</Link>
            </div>
          ) : (
            <>
              <p className="text-muted-foreground text-center mb-8">
                Enter the email you signed up with and we'll send you a reset link.
              </p>
              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="space-y-2">
                  <Label htmlFor="email">Email</Label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-muted-foreground" />
                    <Input
                      id="email"
                      type="email"
                      placeholder="your@email.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="pl-10"
                      data-testid="forgot-email-input"
                      required
                    />
                  </div>
                </div>
                <Button type="submit" className="w-full rounded-full py-6" disabled={isLoading} data-testid="forgot-submit-btn">
                  {isLoading ? 'Sending...' : 'Send Reset Link'}
                </Button>
                {error && <p className="text-destructive text-sm text-center">{error}</p>}
              </form>
              <p className="text-center text-muted-foreground text-sm mt-8">
                Signed up with Google? Use "Continue with Google" on the sign-in page instead.
              </p>
            </>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default ForgotPassword;
