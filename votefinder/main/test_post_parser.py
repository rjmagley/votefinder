from unittest import TestCase
from unittest.mock import Mock

from bs4 import BeautifulSoup

from votefinder.main.PostParser import PostParser


class ReadVotesTests(TestCase):
    def actions(self, html):
        post = Mock(bodySoup=BeautifulSoup(html, 'html.parser'))
        parser = PostParser()
        parser.search_line_for_actions = Mock()
        parser.read_votes(post, [], [])
        return [args[1].strip() for args, _ in parser.search_line_for_actions.call_args_list]

    def test_redundant_bold_wrappers_are_processed_once(self):
        for outer in ('b', 'strong'):
            for inner in ('b', 'strong'):
                with self.subTest(outer=outer, inner=inner):
                    html = f'<{outer}> <i><{inner}>##vote cube</{inner}></i> </{outer}>'
                    self.assertEqual(self.actions(html), ['##vote cube'])

    def test_nested_multiline_actions_keep_their_order(self):
        html = '<b><strong><b>##vote cube\n##unvote</b></strong></b>'
        self.assertEqual(self.actions(html), ['##vote cube', '##unvote'])

    def test_separate_votes_are_not_deduplicated_by_text(self):
        html = ('<div class="quote well"><b>##vote quoted</b></div>'
                '<b>##vote cube</b><strong>##unvote</strong><b>##vote cube</b>')
        self.assertEqual(self.actions(html), ['##vote cube', '##unvote', '##vote cube'])

    def test_distinct_nested_text_is_not_discarded_or_split(self):
        self.assertIn('##vote cube', self.actions('<b><strong>##vote cu</strong>be</b>'))
        self.assertIn('##vote no execute', self.actions('<b><strong>##vote no</strong> execute</b>'))
        self.assertIn('##vote cube', self.actions('<b><strong>##vote cube</strong>!</b>'))
