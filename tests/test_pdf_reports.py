"""Offline regression inputs captured from six saved Fond Kino PDFs.

Fixtures preserve pdfplumber's cell geometry and words, including merged title
cells; the real saved PDFs are also exercised locally before publication.
"""
import json,sys,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import refresh
FIXTURES=Path(__file__).parent/'fixtures'

def document(f):
    table=SimpleNamespace(bbox=f['bbox'],rows=[SimpleNamespace(cells=r) for r in f['rows']],extract=lambda:f['values'])
    page=SimpleNamespace(find_tables=lambda:[table],extract_words=lambda:f['words'],extract_text=lambda:f['summary'])
    class PDF:
        pages=[SimpleNamespace(extract_text=lambda:f['header']),page]
        def __enter__(self):return self
        def __exit__(self,*args):pass
    return PDF()

class SavedReports(unittest.TestCase):
    def parse(self,f,online=None):
        with patch.object(refresh.pdfplumber,'open',return_value=document(f)):
            return refresh.pdf_records(b'saved-fixture',f['report'],online or [])
    def test_all_72_rows_match_verified_gross_and_viewers(self):
        for p in sorted(FIXTURES.glob('*.json')):
            with self.subTest(report=p.stem):
                f=json.loads(p.read_text());r=self.parse(f)
                self.assertEqual([x['gross_rub'] for x in r['records']],f['expected_gross'])
                self.assertEqual([x['viewers'] for x in r['records']],f['expected_viewers'])
                self.assertEqual([x['source_rank'] for x in r['records']],list(range(1,13)))
                self.assertLessEqual(abs(r['detail_minus_published_total_rub']),1)
    def test_first_row_merged_title_and_certificate_identity(self):
        f=json.loads((FIXTURES/'weekend-48.json').read_text())
        first=next(i for i,r in enumerate(f['values']) if r[0]=='1')
        self.assertEqual(len([c for c in f['rows'][first] if c]),16)
        r=self.parse(f)
        self.assertEqual(r['records'][0]['title'],'Голодные игры: Рассвет Жатвы')
        self.assertEqual(r['records'][0]['total_gross_rub'],524665851)
        r=self.parse(f,[dict(certificate='121269926',title='Подтверждённое название ЕАИС')])
        self.assertEqual(r['records'][0]['title'],'Подтверждённое название ЕАИС')
    def test_numeric_corruption_is_rejected(self):
        f=json.loads((FIXTURES/'weekend-48.json').read_text())
        f['summary']=f['summary'].replace('787 884 646','787 000 000')
        with self.assertRaisesRegex(ValueError,'checksum'):self.parse(f)
    def test_wrong_dates_are_rejected(self):
        f=json.loads((FIXTURES/'weekend-48.json').read_text());f['report']['start']='2026-11-19'
        with self.assertRaisesRegex(ValueError,'dates'):self.parse(f)
    def test_incomplete_geometry_is_rejected(self):
        f=json.loads((FIXTURES/'weekend-48.json').read_text())
        for row in f['rows']:
            if len([c for c in row if c])==17:row[next(i for i,c in enumerate(row) if c)]=None
        with self.assertRaisesRegex(ValueError,'no complete data row'):self.parse(f)
