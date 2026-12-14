import unittest
from campus_recupera.match_consistency import report_conflicts, label_codes

class MatchConsistencyTests(unittest.TestCase):
    def test_explicit_label_conflicts_and_specific_categories(self):
        source={'category':'Botellas','description':'Botella azul, tapa negra, etiqueta blanca con letras ABC.'}
        same={'category':'Botellas','description':'Botella azul con etiqueta ABC.'}
        other={'category':'Botellas','description':'Botella con tapa naranja y etiqueta blanca XYZ.'}
        self.assertEqual(label_codes(source),{'ABC'})
        self.assertEqual(report_conflicts(source,same),[])
        self.assertIn('Identificadores',report_conflicts(source,other)[0])
        self.assertTrue(report_conflicts(source,{'category':'Libros y útiles','description':'Cuaderno rojo.'}))
    def test_unknown_multiple_or_generic_labels_do_not_invent_a_conflict(self):
        for text in ['Sin etiqueta conocida','Una etiqueta con un dibujo','etiqueta blanca','etiqueta con letras ilegibles','SIN ETIQUETA ABC','ETIQUETA NO VISIBLE']:
            self.assertEqual(label_codes({'description':text}),set())
        self.assertEqual(report_conflicts({'category':'Otros','description':'Sin detalle'}, {'category':'Botellas','description':'Etiqueta ABC'}),[])
        self.assertEqual(report_conflicts({'category':'Botellas','description':'etiqueta ABC y etiqueta XYZ'}, {'category':'Botellas','description':'etiqueta L9'}),[])
