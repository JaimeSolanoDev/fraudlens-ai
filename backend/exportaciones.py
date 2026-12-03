"""Exportaciones locales de FraudLens: PDF ejecutivo, Excel y CSV."""
from datetime import datetime, timezone
from io import BytesIO
from xml.sax.saxutils import escape
import csv

GOLD = '#A4864E'
INK = '#171614'
PAPER = '#F5F1E8'
PDF_LIMIT = 200


def csv_bytes(headers, rows):
    from io import StringIO
    out = StringIO(newline='')
    writer = csv.writer(out)
    writer.writerow(headers)
    writer.writerows(rows)
    return out.getvalue().encode('utf-8-sig')


def excel_bytes(title, scope, model, notes, summary, headers, rows):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = 'Resumen'
    ws.append(['FRAUDLENS AI', 'GRAPHITE GOLD / 3.5'])
    ws.append([title, scope])
    ws.append(['Modelo', model])
    ws.append(['Generado (UTC)', datetime.now(timezone.utc).isoformat(timespec='seconds')])
    ws.append(['Indicador', 'Valor'])
    for key, value in summary:
        ws.append([key, value])
    ws.append(['Nota', notes])
    ws.column_dimensions['A'].width = 43
    ws.column_dimensions['B'].width = 83
    ws.cell(ws.max_row, 2).alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[ws.max_row].height = 62
    ws.freeze_panes = 'B6'
    data = wb.create_sheet('Detalle')
    data.append(headers)
    for row in rows:
        data.append(row)
    data.freeze_panes = 'A2'
    data.auto_filter.ref = data.dimensions
    for i, header in enumerate(headers, 1):
        data.column_dimensions[get_column_letter(i)].width = 28 if 'Puntuación' in header else 32 if i == len(headers) else 23
    for sheet, index in [(ws, 1), (ws, 5), (data, 1)]:
        for cell in sheet[index]:
            cell.fill = PatternFill('solid', fgColor='171614')
            cell.font = Font(bold=True, color='E7D3A7')
        sheet.row_dimensions[index].height = 26
    if 'Puntuación' in headers:
        j = headers.index('Puntuación') + 1
        for cells in data.iter_rows(min_row=2, min_col=j, max_col=j):
            cells[0].number_format = '0.000000000000000'
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


def pdf_bytes(title, scope, model, notes, summary, headers, rows, chart=None):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, LongTable, KeepTogether
    from reportlab.graphics.shapes import Drawing, Rect, String
    out = BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=100, bottomMargin=48, title=title, author='FraudLens AI')
    gold, ink, paper = map(colors.HexColor, (GOLD, INK, PAPER))
    styles = {
        'title': ParagraphStyle('title', fontName='Times-Roman', fontSize=28, leading=32, textColor=ink, spaceAfter=10),
        'section': ParagraphStyle('section', fontName='Helvetica-Bold', fontSize=12, leading=16, textColor=ink, spaceBefore=14, spaceAfter=8),
        'body': ParagraphStyle('body', fontName='Helvetica', fontSize=10, leading=15, textColor=colors.HexColor('#514B40'), spaceAfter=8),
    }
    def p(text, style='body'): return Paragraph(escape(str(text)), styles[style])
    def frame(c, d):
        w,h = A4
        c.setFillColor(ink); c.rect(0,h-78,w,78,fill=1,stroke=0)
        c.setStrokeColor(gold); c.setLineWidth(1); c.roundRect(42,h-57,34,34,3,stroke=1,fill=0)
        c.setLineWidth(1.8); path=c.beginPath(); path.moveTo(51,h-48); path.lineTo(51,h-32); path.lineTo(67,h-32); path.moveTo(51,h-40); path.lineTo(62,h-40); path.moveTo(61,h-44); path.lineTo(61,h-48); path.lineTo(67,h-48); c.drawPath(path)
        c.setFillColor(colors.HexColor('#E9DFCD')); c.setFont('Helvetica-Bold',15); c.drawString(88,h-37,'FRAUDLENS AI')
        c.setFillColor(colors.HexColor('#C9AC78')); c.setFont('Helvetica',8); c.drawString(88,h-50,'PRIVATE RISK INTELLIGENCE  /  GRAPHITE GOLD')
        c.setStrokeColor(gold); c.line(42,35,w-42,35)
        c.setFillColor(ink); c.setFont('Helvetica',8); c.drawString(42,23,'FraudLens AI  |  Prototipo experimental'); c.drawRightString(w-42,23,f'Página {d.page}')
    story = [p(title,'title'),p(f'{scope} | Modelo: {model}'),p('Generado (UTC): '+datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M')),p('01 / Resumen ejecutivo','section')]
    table = Table([[p(k),p(f'{v:,.2f}' if isinstance(v,float) else f'{v:,}' if isinstance(v,int) else v)] for k,v in summary],colWidths=[270,241], hAlign='LEFT')
    table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),paper),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#D7CDBB')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),2)]))
    story.append(table)
    if chart:
        d=Drawing(510, 22+len(chart)*30)
        maxval=max([abs(v) for _,v in chart]+[1])
        for i,(label,val) in enumerate(chart):
            y= d.height-24-i*30
            d.add(String(0,y+10,label,fontName='Helvetica',fontSize=9,fillColor=ink))
            d.add(Rect(155,y+3,205,10,fillColor=paper,strokeColor=None))
            d.add(Rect(155,y+3,205*abs(val)/maxval,10,fillColor=gold,strokeColor=None))
            d.add(String(365,y+4,f'{val:,.0f}',fontName='Helvetica',fontSize=9,fillColor=ink))
        story.extend([Spacer(1,12),d])
    story.extend([p('02 / Alcance y conclusiones','section'),p(notes)])
    if rows:
        story.append(p('03 / Detalle de operaciones' if 'Transacción' in headers else '03 / Detalle del escenario','section'))
        if len(rows)>PDF_LIMIT:
            story.append(p(f'Extracto de {PDF_LIMIT:,} de {len(rows):,} registros del alcance seleccionado. Excel y CSV contienen todos los registros.'))
        def fmt(v, header):
            if header == 'Puntuación': return format(float(v),'.12g')
            if isinstance(v,float): return f'{v:,.2f}'
            return str(v)
        display = [[str(h) for h in headers]]+[[fmt(v,h) for h,v in zip(headers,r)] for r in rows[:PDF_LIMIT]]
        widths = [90,105,145,171] if len(headers)==4 else [255,256] if len(headers)==2 else [511/len(headers)]*len(headers)
        detail=LongTable(display,colWidths=widths,repeatRows=1,hAlign='LEFT')
        detail.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),ink),('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#E7D3A7')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,paper]),('LINEBELOW',(0,0),(-1,-1),.25,colors.HexColor('#D7CDBB'))]))
        story.append(detail)
    doc.build(story,onFirstPage=frame,onLaterPages=frame)
    return out.getvalue()
