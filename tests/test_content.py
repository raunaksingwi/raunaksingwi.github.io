"""Public website content checks. Run: python3 -B -m unittest discover -s tests."""
import re
import unittest
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text()


def text(markup):
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', markup)).split())


def block(tag, name):
    match = re.search(r'<' + tag + r'\b[^>]*id="' + name + r'"[^>]*>(.*?)</' + tag + '>', HTML, re.S)
    return text(match[1]) if match else ''


class PersonalWebsiteTests(unittest.TestCase):
    def test_custom_domain_kept(self):
        self.assertEqual((ROOT / 'CNAME').read_text().strip(), 'raunaksingwi.com')

    def test_no_external_runtime_dependencies(self):
        self.assertNotRegex(HTML, r'<script[^>]+src="https?://')
        self.assertNotRegex(HTML, r'<link[^>]+rel="stylesheet"[^>]+href="https?://')
        self.assertNotIn('<script src=', HTML)

    def test_local_assets_exist(self):
        refs = re.findall(r'(?:src|href)="(assets/[^"#]+)"', HTML)
        for srcset in re.findall(r'srcset="([^"]+)"', HTML):
            refs += [part.split()[0] for part in srcset.split(',')]
        for ref in refs:
            self.assertTrue((ROOT / ref).is_file(), ref)
        self.assertTrue((ROOT / 'assets/og.jpg').is_file())

    def test_static_only(self):
        self.assertTrue((ROOT / '.nojekyll').is_file())

    def test_ceo_before_personal(self):
        self.assertLess(HTML.index('id="hero"'), HTML.index('id="personal"'))
        self.assertLess(HTML.index('id="background"'), HTML.index('id="products"'))
        self.assertLess(HTML.index('id="products"'), HTML.index('id="speaking"'))
        self.assertLess(HTML.index('id="speaking"'), HTML.index('id="personal"'))
        hero = block('section', 'hero')
        self.assertIn('Founder & CEO of Ravix', hero)
        self.assertIn('Raunak Singwi', hero)
        self.assertIn('I’m building Ravix, where engineering teams work with coding agents together.', hero)
        self.assertIn('South Park Commons', hero)
        self.assertIn('Founder Fellow', hero)
        self.assertIn('Rushabh', hero)
        self.assertNotIn('Poet', hero)
        self.assertNotIn('skate', hero.lower())
        hero_html = HTML.split('id="hero"', 1)[1].split('id="background"', 1)[0]
        self.assertIn('href="https://ravix.sh"', hero_html)

    def test_credibility_and_products(self):
        background = block('section', 'background')
        for phrase in (
            '2x O-1 visa recipient.',
            '12 published US patents',
            'in cloud infrastructure, edge computing, and container security.',
            'Before Ravix: VMware, Salesforce, and Cloaked.',
            'At VMware I worked in the Office of the CTO and xLabs, won the VMware Global Hackathon twice, and was selected four times for RADIO, VMware’s R&D Innovation Offsite (roughly the top 10% of R&D).',
        ):
            self.assertIn(phrase, background)
        self.assertIn('href="https://patents.google.com/?inventor=Raunak+Ravindra+Singwi"', HTML)
        products = block('section', 'products')
        self.assertIn('Ravix', products)
        self.assertIn('Coding agents, now multiplayer. Your team joins the agent’s thread, prompts it, leaves comments, and tries the app together.', products)
        self.assertNotIn('Persistent cloud sandbox', products)
        self.assertNotIn('Ravioli', products)
        self.assertIn('href="https://ravix.sh"', HTML)
        self.assertNotIn('tryravioli.com', HTML)

    def test_no_invented_hype_or_private_links(self):
        visible = text(HTML)
        for phrase in (
            '$400', '400K', '30,000', 'meet.google.com', 'ravi.app', 'Jino',
            'revolutionary', 'cutting-edge', 'world-class', 'unicorn', 'visionary',
            'disrupt', '10x',
        ):
            self.assertNotIn(phrase, HTML)
            self.assertNotIn(phrase.lower(), visible.lower())
        self.assertNotIn('<em>', HTML)
        self.assertNotIn('show-all', HTML)

    def test_speaking_order(self):
        speaking = block('section', 'speaking')
        self.assertIn('Public speaking', speaking)
        items = re.findall(r'<li>(.*?)</li>', re.search(r'<ol class="awards"[^>]*>(.*?)</ol>', HTML, re.S)[1], re.S)
        self.assertEqual(len(items), 11)
        places = [text(item) for item in items]
        self.assertIn('Jamia Millia Islamia', places[0])
        self.assertTrue(places[0].startswith('2nd'))
        self.assertIn('IIM Bangalore', places[1])
        self.assertIn('Intra-College', places[-1])
        for phrase in ('Jamia Millia Islamia', 'IIM Bangalore', 'Orator of the Year', 'Toastmasters'):
            self.assertIn(phrase, speaking)

    def test_personal_section(self):
        personal = block('section', 'personal')
        for phrase in ('Poetry', 'Skateboarding', 'Stand-up comedy'):
            self.assertIn(phrase, personal)
        self.assertIn('href="https://www.instagram.com/raunaksingwi.poetry/"', HTML)
        self.assertLess(len(personal), len(block('section', 'background')))

    def test_contact_links(self):
        for url in (
            'mailto:raunaksingwi7@gmail.com',
            'https://www.linkedin.com/in/raunak-singwi',
            'https://x.com/raunak_singwi',
            'https://github.com/raunaksingwi',
            'https://www.youtube.com/@raunaksingwi',
            'https://www.instagram.com/raunaksingwi/',
        ):
            self.assertIn('href="' + url + '"', HTML)

    def test_no_company_name_location_or_booking(self):
        visible = text(HTML)
        self.assertIsNone(re.search(r'\bRavi\b', visible))
        self.assertNotIn('Ravi Inc', HTML)
        self.assertNotIn('San Francisco', HTML)
        self.assertNotIn('Book time', HTML)
        self.assertNotIn('raunaksingwi.com/cal', HTML)
        self.assertNotIn('/cal', HTML)
        self.assertNotIn('Ravioli', HTML)
        self.assertNotIn('tryravioli.com', HTML)
        self.assertNotIn('O-1A', HTML)
        self.assertNotIn('August 2026', HTML)
        self.assertNotIn('New York', HTML)
        self.assertNotIn('$', HTML)
        self.assertNotIn('\u2014', HTML)
        self.assertNotIn('\u2013', HTML)

    def test_meta(self):
        for needle in (
            'og:image', 'og:image:alt', 'twitter:card', 'rel="canonical"',
            'name="description"', 'favicon.svg', 'Founder',
        ):
            self.assertIn(needle, HTML)
        title = re.search(r'<title>(.*?)</title>', HTML)[1]
        self.assertEqual(unescape(title), 'Raunak Singwi, Founder & CEO of Ravix')
        desc = re.search(r'name="description" content="(.*?)"', HTML)[1]
        self.assertEqual(
            unescape(desc),
            'Founder & CEO of Ravix, multiplayer coding agents. 2x O-1 visa recipient with 12 published US patents.',
        )

    def test_shortcut_paths_are_not_files(self):
        for path in ('li', 'insta', 'x', 'meets', 'yt'):
            self.assertFalse((ROOT / path).exists())
            self.assertFalse((ROOT / (path + '.html')).exists())


if __name__ == '__main__':
    unittest.main()
