import React, { useEffect, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Button } from '../components/ui/button';
import { useAuth, API } from '../App';
import { CircleDot, MailCheck } from 'lucide-react';

// Opened from the link in the welcome email. Verifying adds the free starter credits once.
const VerifyEmail = () => {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token') || '';
  const { user, updateUser } = useAuth();
  const [state, setState] = useState(token ? 'working' : 'missing');
  const [credits, setCredits] = useState(0);
  const [error, setError] = useState('');
  const sent = useRef(false);

  useEffect(() => {
    if (!token || sent.current) return;
    sent.current = true;
    (async () => {
      try {
        const res = await fetch(`${API}/auth/verify-email`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ token }),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
          throw new Error(typeof data.detail === 'string' ? data.detail : 'This verification link is invalid or has expired.');
        }
        setCredits(data.credits_added || 0);
        setState('done');
      } catch (err) {
        setError(err.message);
        setState('error');
      }
    })();
  }, [token]);

  // Signed in on this browser: show the new balance without a reload
  useEffect(() => {
    if (state === 'done' && user) {
      updateUser({ email_verified: true, credits: (user.credits || 0) + credits });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state]);

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
        <div className="glass-card p-10 text-center">
          <div className="flex items-center justify-center gap-2 mb-8">
            <CircleDot className="w-8 h-8 text-primary" />
            <span className="font-heading text-2xl">MandalaMuse</span>
          </div>
          {state === 'working' && <p className="text-muted-foreground">Verifying your email…</p>}
          {state === 'missing' && (
            <p className="text-muted-foreground">This link is missing its code. Sign in and send a new verification email from your gallery.</p>
          )}
          {state === 'done' && (
            <div className="space-y-6" data-testid="verify-done">
              <MailCheck className="w-12 h-12 text-primary mx-auto" />
              <h1 className="font-heading text-3xl">Email verified</h1>
              <p className="text-muted-foreground">
                {credits > 0 ? `${credits} free credits were added to your account.` : 'Your account was already verified.'}
              </p>
              <Link to={user ? '/studio' : '/login'}>
                <Button className="w-full rounded-full py-6">{user ? 'Open the Studio' : 'Sign In'}</Button>
              </Link>
            </div>
          )}
          {state === 'error' && (
            <div className="space-y-6">
              <p className="text-destructive">{error}</p>
              <Link to={user ? '/dashboard' : '/login'}>
                <Button variant="outline" className="w-full rounded-full py-6">{user ? 'Back to your gallery' : 'Sign In'}</Button>
              </Link>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default VerifyEmail;
