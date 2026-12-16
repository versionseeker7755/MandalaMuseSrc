import React, { useState } from 'react';
import { toast } from 'sonner';
import { useAuth, API } from '../App';
import { Mail } from 'lucide-react';

// Shown until a new account verifies its email; the free credits arrive with verification.
const VerifyEmailBanner = () => {
  const { user, token } = useAuth();
  const [sending, setSending] = useState(false);
  if (!user || user.email_verified !== false) return null;

  const resend = async () => {
    setSending(true);
    try {
      const res = await fetch(`${API}/auth/resend-verification`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        credentials: 'include',
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Could not send the email.');
      toast.success(data.message || 'Verification email sent.');
    } catch (err) {
      toast.error(err.message);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="glass-card border-primary/40 p-4 mb-8 flex flex-col sm:flex-row sm:items-center gap-3" data-testid="verify-email-banner">
      <Mail className="w-5 h-5 text-primary flex-shrink-0" />
      <p className="text-sm flex-1">
        Verify your email to get your <strong>10 free credits</strong>. We sent a link to {user.email}.
      </p>
      <button onClick={resend} disabled={sending} className="text-sm font-semibold text-primary hover:underline disabled:opacity-50 text-left">
        {sending ? 'Sending…' : 'Resend the email'}
      </button>
    </div>
  );
};

export default VerifyEmailBanner;
