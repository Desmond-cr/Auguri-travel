# Booking email (frontend - EmailJS)

This project uses EmailJS on the frontend to send booking/contact confirmation emails.

What to configure:
- Public key (user ID): replace the `emailjs.init('...')` value in `templates/index.html` and `templates/contact.html` with your EmailJS public key.
- `service` and `template` IDs: replace the placeholder values passed to `emailjs.send(...)` in the templates with your EmailJS `service_xxx` and `template_xxx` IDs.

No backend environment variables are required for EmailJS.

After updating the templates, redeploy or refresh the site.

