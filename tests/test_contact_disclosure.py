"""Read-only regression checks for the static hospital contact experience."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ContactDisclosureTests(unittest.TestCase):
    def test_form_kept_but_is_not_claimed_as_delivery(self):
        text = (ROOT / "contact.html").read_text(encoding="utf-8")
        self.assertIn('id="contact-form"', text)
        self.assertIn('id="cf-message"', text)
        self.assertIn("This static site cannot send messages.", text)
        self.assertIn("This information page cannot send inquiries or book appointments.", text)
        self.assertNotIn("our team will get back to you", text)
        self.assertNotIn("Use the form and we'll respond", text)

    def test_contact_navigation_is_not_described_as_booking(self):
        for name in ("home.html", "contact.html"):
            with self.subTest(name=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertNotIn("Book a Visit", text)
                self.assertIn('href="contact.html"', text)
                self.assertIn("Contact options", text)

    def test_about_and_gallery_do_not_promise_booking_or_message_delivery(self):
        for name in ("about.html", "gallery.html"):
            with self.subTest(name=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn('href="contact.html"', text)
                self.assertIn("Contact options", text)
                self.assertNotIn("Book a Visit", text)
                self.assertNotIn("Send us a message", text)
        about = (ROOT / "about.html").read_text(encoding="utf-8")
        self.assertNotIn("reach out and our team will be glad to help", about)

    def test_every_page_footer_links_to_truthful_contact_options(self):
        for name in ("home.html", "about.html", "gallery.html", "contact.html"):
            with self.subTest(page=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn('href="contact.html">Contact options →</a>', text)
                self.assertNotIn("Send us a message →", text)

    def test_essential_contact_information_does_not_depend_on_scroll_reveal(self):
        text = (ROOT / "contact.html").read_text(encoding="utf-8")
        self.assertIn('class="form-card"', text)
        self.assertIn('class="info-stack"', text)
        self.assertNotIn('class="form-card reveal"', text)
        self.assertNotIn('class="info-stack reveal"', text)
        self.assertIn("<noscript>", text)

    def test_local_review_fields_remain_but_cannot_leak_via_native_get(self):
        text = (ROOT / "contact.html").read_text(encoding="utf-8")
        form = text.split('<form id="contact-form">', 1)[1].split("</form>", 1)[0]
        for field in ("name", "email", "phone", "message"):
            self.assertIn(f'id="cf-{field}"', form)
            self.assertNotIn(f'name="{field}"', form)
        self.assertIn('role="status"', form)
        self.assertIn('<button type="submit" class="btn btn-teal" disabled>', form)
        self.assertIn("<noscript>", form)
        js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
        handler = js.split('/* Static demonstration:', 1)[1]
        self.assertLess(handler.index('e.preventDefault()'), handler.index('submit.disabled = false'))
        self.assertIn('Not sent:', handler)


    def test_home_statistics_have_truthful_static_fallbacks(self):
        import re
        text = (ROOT / "home.html").read_text(encoding="utf-8")
        counters = re.findall(r'<b data-count="(\d+)"(?: data-suffix="([^"]*)")?>([^<]*)</b>', text)
        self.assertEqual(len(counters), 4)
        for value, suffix, display in counters:
            with self.subTest(value=value, suffix=suffix):
                self.assertEqual(display, value + suffix)


    def test_home_counters_respect_reduced_motion(self):
        js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
        counters = js.split("/* animated counters in stats strip */", 1)[1].split("/* reveal on scroll */", 1)[0]
        guard = counters.split("var statObs", 1)[0]
        self.assertIn('!window.matchMedia || !window.matchMedia("(prefers-reduced-motion: reduce)").matches', guard)
        self.assertIn('"IntersectionObserver" in window', guard)
        self.assertIn("requestAnimationFrame(step)", counters)


    def test_hero_rotation_stops_on_interaction(self):
        js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
        hero = js.split("/* hero crossfade slideshow */", 1)[1].split("/* animated counters in stats strip */", 1)[0]
        self.assertIn('hero.addEventListener("focusin", stopRotation)', hero)
        self.assertIn('hero.addEventListener("mouseenter", stopRotation)', hero)
        self.assertIn('if (timer !== null) clearInterval(timer);', hero)
        self.assertIn('timer = null;', hero)
        self.assertIn('stopRotation();\n        show(i);', hero)
        self.assertIn('prefers-reduced-motion: reduce', hero)


if __name__ == "__main__":
    unittest.main()
