"""Write data/preston_phenology_124.xlsx (README, observations, species, flags, dictionary)."""
import csv, json
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter
from dictionary import OBS, SP
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data')+'/'
S=json.load(open(D+'preston_phenology_124_summary.json'))['summary']
wb=Workbook(); ws=wb.active; ws.title='README'
lines=[
 'Rev. T. A. Preston\'s flowering tables, Marlborough, 1865-1873: transcription of all 124 species',
 'Source: Report of the Marlborough College Natural History Society, No. 18 (Christmas 1873), pp. 96-166; tables pp. 105-166. Internet Archive item reportmarlborou01unkngoog.',
 'https://archive.org/details/reportmarlborou01unkngoog',
 'Transcribed by Tim Daw, Sarsen.org, from the page images (OCR used only as a cross-check), December 2026.',
 f'{S["n_species"]} species, {S["n_rows"]} species-years, {S["n_observations"]} first-flowering dates (one year blank in the original).',
 f'Flags: {S["n_doubtful_values"]} doubtful values; {S["n_doubtful_duration"]} doubtful duration end dates; {S["n_preston_queries"]} dates that Preston himself marked "?"; {S["n_glyph_resolved"]} ambiguous 3/8 glyphs settled from his printed variations.',
 'Checks: every year was checked against Preston\'s printed nine-year means, his printed variations, his earliest/latest dates and difference, and against other tables sharing the same date (259 shared dates; one conflict, flagged). Values are kept as printed; misprints in his summary rows are recorded, not corrected.',
 'Sheets: observations (one row per species-year), species (one row per species, with temperature sensitivity), flags, dictionary.',
 'Licence: data values transcribed from a public-domain 1873 publication. Please cite the report page and this transcription.',
]
for i,l in enumerate(lines,1): ws.cell(i,1,l)
ws['A1'].font=Font(bold=True,size=13); ws.column_dimensions['A'].width=140
for name in ('observations','species','flags'):
    rows=list(csv.reader(open(D+f'preston_phenology_124_{name}.csv',encoding='utf-8')))
    w=wb.create_sheet(name)
    for r in rows:
        out=[]
        for v in r:
            try: out.append(int(v) if v.lstrip('-').isdigit() else float(v) if v.replace('.','',1).lstrip('-').replace('.','',1).isdigit() else v)
            except: out.append(v)
        w.append(out)
    for c in w[1]: c.font=Font(bold=True)
    w.freeze_panes='A2'
    for i,h in enumerate(rows[0],1): w.column_dimensions[get_column_letter(i)].width=min(40,max(9,len(h)+2))
    w.auto_filter.ref=w.dimensions
d=wb.create_sheet('dictionary'); d.append(['file','column','meaning'])
for c,m in OBS: d.append(['observations',c,m])
for c,m in SP: d.append(['species',c,m])
for c in d[1]: c.font=Font(bold=True)
d.column_dimensions['B'].width=45; d.column_dimensions['C'].width=120
wb.save(D+'preston_phenology_124.xlsx'); print('ok')
