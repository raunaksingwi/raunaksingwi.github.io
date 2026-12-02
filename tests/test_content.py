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

    def test_section_order_and_hero(self):
        self.assertLess(HTML.index('id="hero"'), HTML.index('id="ravix"'))
        self.assertLess(HTML.index('id="ravix"'), HTML.index('id="background"'))
        self.assertLess(HTML.index('id="background"'), HTML.index('id="speaking"'))
        self.assertLess(HTML.index('id="speaking"'), HTML.index('id="off-hours"'))
        self.assertLess(HTML.index('id="off-hours"'), HTML.index('id="contact"'))
        hero = block('section', 'hero')
        self.assertIn('Founder & CEO, Ravix', hero)
        self.assertIn('I’m building multiplayer coding agents.', hero)
        self.assertIn('Ravix puts your agent’s thread where the whole team can join it: prompt the agent, leave comments, try the running app together.', hero)
        self.assertIn('I co-founded it with my brother, Rushabh.', hero)
        self.assertIn('We’re backed by South Park Commons, where I’m a Founder Fellow.', hero)
        self.assertNotIn('Poet', hero)
        self.assertNotIn('skate', hero.lower())
        hero_html = re.search(r'id="hero".*?</section>', HTML, re.S)[0]
        self.assertIn('href="https://ravix.sh"', hero_html)

    def test_ravix_and_background(self):
        ravix = block('section', 'ravix')
        self.assertIn('Now', ravix)
        self.assertIn('Ravix', ravix)
        self.assertIn('Coding agents, now multiplayer. Share a Claude Code or Codex thread with your team. Teammates join, prompt the agent, comment on its decisions, and try the app as it runs. The context stops living on one laptop.', ravix)
        self.assertIn('ravix.sh', ravix)
        self.assertNotIn('Persistent cloud sandbox', ravix)
        background = block('section', 'background')
        facts = re.findall(r'<p class="fact">(.*?)</p>', HTML, re.S)
        self.assertEqual(len(facts), 4)
        visible = [text(item) for item in facts]
        self.assertTrue(visible[0].startswith('12 published US patents'))
        self.assertIn('in cloud infrastructure, edge computing, and container security.', visible[0])
        self.assertIn('VMware, Office of the CTO and xLabs. Won the VMware Global Hackathon twice. Selected four times for RADIO, VMware’s R&D Innovation Offsite (roughly the top 10% of R&D).', visible[1])
        self.assertEqual(visible[2], 'Previously at Salesforce and Cloaked.')
        self.assertEqual(visible[3], '2x O-1 visa recipient.')
        self.assertIn(visible[0], background)
        self.assertLess(background.index(visible[0]), background.index(visible[1]))
        self.assertLess(background.index(visible[1]), background.index(visible[2]))
        self.assertLess(background.index(visible[2]), background.index(visible[3]))
        self.assertIn('href="https://patents.google.com/?inventor=Raunak+Ravindra+Singwi"', HTML)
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
        self.assertIn('Speaking', speaking)
        self.assertIn('Debate, elocution, and impromptu speaking, 2015 to 2019.', speaking)
        items = re.findall(r'<li>(.*?)</li>', re.search(r'<ol class="awards"[^>]*>(.*?)</ol>', HTML, re.S)[1], re.S)
        self.assertEqual(len(items), 11)
        places = [text(item) for item in items]
        self.assertIn('Jamia Millia Islamia', places[0])
        self.assertTrue(places[0].startswith('2nd'))
        self.assertIn('IIM Bangalore', places[1])
        self.assertIn('Intra-College', places[-1])
        for phrase in ('Jamia Millia Islamia', 'IIM Bangalore', 'Orator of the Year', 'Toastmasters'):
            self.assertIn(phrase, speaking)

    def test_off_hours_and_contact(self):
        off = block('section', 'off-hours')
        self.assertIn('Off hours', off)
        self.assertIn('What I do when the laptop’s closed.', off)
        self.assertIn('Poetry on Instagram', off)
        self.assertIn('Skateboarding', off)
        self.assertIn('Stand-up comedy', off)
        self.assertIn('href="https://www.instagram.com/raunaksingwi.poetry/"', HTML)
        contact = block('footer', 'contact')
        self.assertIn('Contact', contact)
        self.assertIn('Email is the fastest way to reach me.', contact)
        self.assertIn('© 2026 Raunak Singwi · Back to top', contact)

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
        self.assertEqual(unescape(title), 'Raunak Singwi · Founder & CEO, Ravix')
        desc = re.search(r'name="description" content="(.*?)"', HTML)[1]
        self.assertEqual(
            unescape(desc),
            'Founder & CEO of Ravix: coding agents, now multiplayer. Backed by South Park Commons. 12 US patents. 2x O-1 visa recipient.',
        )
        for attr in ('og:description', 'twitter:description'):
            meta = re.search(attr.replace(':', r'.') if False else r'property="%s" content="(.*?)"' % attr if attr.startswith('og') else r'name="%s" content="(.*?)"' % attr, HTML)
            self.assertEqual(unescape(meta[1]), unescape(desc))

    def test_shortcut_paths_are_not_files(self):
        for path in ('li', 'insta', 'x', 'meets', 'yt'):
            self.assertFalse((ROOT / path).exists())
            self.assertFalse((ROOT / (path + '.html')).exists())


if __name__ == '__main__':
    unittest.main()
