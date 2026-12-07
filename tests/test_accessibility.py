"""Structural regressions complement (and never replace) rendered axe/manual checks."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

WEB = Path(__file__).resolve().parents[1] / 'campus_recupera' / 'web'
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}


class Structure(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.nodes, self.stack, self.errors = [], [], []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        node = {'tag': tag, 'attrs': dict(attrs), 'parents': list(self.stack)}
        self.nodes.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]['tag'] == tag:
                del self.stack[index:]
                break

    def issues(self):
        ids = [n['attrs']['id'] for n in self.nodes if 'id' in n['attrs']]
        issues = []
        if len(ids) != len(set(ids)):
            issues.append('duplicate IDs')
        by_id = {n['attrs']['id']: n for n in self.nodes if 'id' in n['attrs']}
        labels = [n for n in self.nodes if n['tag'] == 'label']
        for node in self.nodes:
            tag, attrs = node['tag'], node['attrs']
            if tag in {'div', 'span'} and attrs.get('aria-label') and not attrs.get('role'):
                issues.append('generic element has unsupported accessible name')
            if tag == 'img' and 'alt' not in attrs:
                issues.append('image without text alternative')
            if 'tabindex' in attrs and int(attrs['tabindex']) > 0:
                issues.append('positive tabindex')
            if tag == 'dialog' and not (attrs.get('aria-label') or attrs.get('aria-labelledby')):
                issues.append('unnamed dialog')
            for relation in ['aria-labelledby', 'aria-describedby', 'aria-controls']:
                if any(ref not in by_id for ref in attrs.get(relation, '').split()):
                    issues.append('broken ' + relation)
            if tag in {'input', 'textarea', 'select'} and attrs.get('type') not in {'hidden', 'submit', 'button'}:
                labelled = attrs.get('aria-label') or attrs.get('aria-labelledby') or any(
                    any(parent is label for parent in node['parents']) or (attrs.get('id') and label['attrs'].get('for') == attrs['id'])
                    for label in labels)
                if not labelled:
                    issues.append('unnamed form control')
        for label in labels:
            nested = [n for n in self.nodes if any(parent is label for parent in n['parents']) and n['tag'] in {'input', 'select', 'textarea', 'button'}]
            if len(nested) > 1:
                issues.append('label contains multiple controls')
        return issues


class AccessibilityStructureTests(unittest.TestCase):
    def test_pages_have_names_labels_landmarks_and_consistent_relationships(self):
        for page in ['home.html', 'index.html', 'auth.html', 'account.html']:
            with self.subTest(page=page):
                structure = Structure((WEB / page).read_text())
                self.assertEqual(structure.issues(), [])
                self.assertEqual(sum(n['tag'] == 'main' for n in structure.nodes), 1)
                self.assertTrue(any(n['tag'] == 'html' and n['attrs'].get('lang') == 'es' for n in structure.nodes))
                self.assertTrue(any(n['tag'] == 'title' for n in structure.nodes))
                self.assertTrue(any(n['tag'] == 'a' and 'skip-link' in n['attrs'].get('class', '') for n in structure.nodes))

    def test_checker_detects_ambiguous_labels_and_missing_dialog_name(self):
        issues = Structure('<dialog><label>Clave<input><button>Mostrar</button></label></dialog>').issues()
        self.assertIn('unnamed dialog', issues)
        self.assertIn('label contains multiple controls', issues)

    def test_checker_detects_generic_elements_with_unsupported_names(self):
        self.assertIn('generic element has unsupported accessible name', Structure('<div aria-label=Opciones></div>').issues())

    def test_checker_detects_broken_accessible_relationships(self):
        self.assertIn('broken aria-describedby', Structure('<input aria-label="Correo" aria-describedby="missing">').issues())
