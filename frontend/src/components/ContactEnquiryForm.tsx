import { FormEvent, useState } from "react";
import { ArrowRight, Mail, Send } from "lucide-react";

const API = (import.meta as ImportMeta & { env: Record<string, string | undefined> }).env.VITE_API_BASE_URL ?? "";

export default function ContactEnquiryForm() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [type, setType] = useState("traveller");
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [website, setWebsite] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setNotice(""); setError("");
    try {
      const response = await fetch(`${API}/api/v1/contact/enquiries/`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, enquiry_type: type, subject, message, website }),
      });
      const data = await response.json();
      if (!response.ok) {
        const detail = data.detail || Object.values(data).flat().join(" ");
        throw new Error(detail || "Your enquiry could not be sent. Please try again.");
      }
      setNotice(data.detail || "Thank you. Your enquiry has been sent.");
      setName(""); setEmail(""); setSubject(""); setMessage(""); setWebsite("");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Your enquiry could not be sent. Please try again.");
    } finally { setBusy(false); }
  }

  return <section className="site-contact-form-section">
    <div className="site-contact-form-intro"><p className="site-pages-eyebrow"><Mail size={15}/> SEND US A MESSAGE</p><h2>How can we help?</h2><p>Send your question directly to the XGetawaySX team. We’ll use your reply address only to respond to this enquiry.</p><p className="site-contact-email">Prefer email? <a href="mailto:info@courtesydesignssoluxions.co.za">info@courtesydesignssoluxions.co.za</a></p></div>
    <form className="site-contact-form" onSubmit={submit}>
      {notice && <p className="site-contact-success" role="status">{notice}</p>}
      {error && <p className="site-contact-error" role="alert">{error}</p>}
      <div className="site-contact-form-row"><label>Your name<input value={name} onChange={e=>setName(e.target.value)} autoComplete="name" maxLength={120} required/></label><label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} autoComplete="email" maxLength={254} required/></label></div>
      <label>What is your enquiry about?<select value={type} onChange={e=>setType(e.target.value)}><option value="traveller">Planning a getaway</option><option value="partner">Tourism partnership</option><option value="general">General question</option></select></label>
      <label>Subject <span>(optional)</span><input value={subject} onChange={e=>setSubject(e.target.value)} maxLength={160}/></label>
      <label>Your message<textarea value={message} onChange={e=>setMessage(e.target.value)} rows={6} minLength={10} maxLength={5000} required/></label>
      <div className="site-contact-honeypot" aria-hidden="true"><label>Leave this field empty<input tabIndex={-1} autoComplete="off" value={website} onChange={e=>setWebsite(e.target.value)}/></label></div>
      <button className="site-pages-primary" type="submit" disabled={busy}>{busy ? "Sending…" : "Send enquiry"} <Send size={15}/></button>
      <p className="site-contact-privacy">Please do not include passwords, payment card details or other sensitive information.</p>
    </form>
  </section>;
}
