"""Assemble the data panels, conceptual diagrams and annotations into S23 plates."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace as ns
import fitz
from .fonts import resolve

def compose(w, mode, full_size):
    doc = P = key = None
    inputs = json.loads((w / 'inputs.json').read_text(encoding='utf-8'))
    agg = inputs['values']
    rat = agg['scale_n']
    (acc, select) = (agg['access'], agg['selected'])
    (v, q) = (ns(**agg), ns(**inputs['flow']))
    (_, paths) = resolve(mode)
    for name in ('preview', 'overleaf/figures', 'artwork'):
        (w / name).mkdir(parents=True, exist_ok=True)

    def color(c):
        return tuple((int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    navy = color('142344')
    teal = color('00755F')
    edge = color('B9CAD8')
    slt = color('38536A')
    blue = color('294975')
    red = color('A63A22')
    pale = color('F2F6FA')
    mint = color('E9F6F2')
    white = (1, 1, 1)
    fonts = {key: fitz.Font(fontfile=str(path)) for (key, path) in zip(('Reg', 'Bld', 'Itl'), paths)}
    W = 540
    art = w / 'artwork'
    l = w / 'overleaf/figures'
    work = w / 'preview'
    used = []
    overflow = []
    log = []

    def new(id, h):
        nonlocal doc, P, key
        key = 'Figure_' + str(id)
        doc = fitz.open()
        P = doc.new_page(width=W, height=h)
        for font in fonts:
            P.insert_font(fontname=font, fontbuffer=fonts[font].buffer)
        line(2, 1, W - 2, 1, navy, 1.4)

    def r(x, y, b, h, fill, border=None):
        P.draw_rect(fitz.Rect(x, y, x + b, y + h), color=border, fill=fill, width=0.5)

    def line(x, y, x2, y2, c=edge, sz=0.55):
        P.draw_line((x, y), (x2, y2), color=c, width=sz)

    def tx(x, y, s, font='Reg', size=11, c=navy, a='left', maxw=None):
        s = str(s)
        length = fonts[font].text_length(s, fontsize=size)
        if maxw and length > maxw + 0.8:
            overflow.append([key, s, round(length), maxw])
        if a == 'center':
            x -= length / 2
        if a == 'right':
            x -= length
        if x < 0 or x + length > W + 0.5 or y > P.rect.height - 1:
            overflow.append([key, s, x, y])
        P.insert_text((x, y), s, fontname=font, fontsize=size, color=c)

    def ctr(x, y, s, size=11, c=navy, font='Bld', limit=None):
        tx(x, y, s, font, size, c, 'center', limit)

    def head(a, title, x, y, width):
        r(x, y, 15, 15, navy)
        ctr(x + 7.5, y + 11.4, a, 11, white)
        tx(x + 20, y + 11.8, title, 'Bld', 11.65, navy, maxw=width - 21)

    def panel(n, x, y, b, h):
        f = fitz.open(w / 'panels' / ('f' + n + '.pdf'))
        box = fitz.Rect(x, y, x + b, y + h)
        rect = f[0].rect
        fac = min(b / rect.width, h / rect.height)
        log.append((key, n, round(fac, 3)))
        P.show_pdf_page(box, f, 0)
        used.append(n)
        f.close()

    def arrow(x, y, xx, yy):
        line(x, y, xx, yy, blue, 1)
        pts = [(xx - 4, yy - 2.5), (xx, yy), (xx - 4, yy + 2.5)] if x != xx else [(xx - 2.5, yy - 4), (xx, yy), (xx + 2.5, yy - 4)]
        P.draw_polyline(pts, color=blue, fill=blue, width=0.5)

    def box(x, y, b, t, sub, hl=False, h=42):
        r(x, y, b, h, mint if hl else pale, edge)
        r(x, y, 2.4, h, teal if hl else blue)
        ctr(x + b / 2, y + 16, t, 11.7, teal if hl else navy, limit=b - 6)
        ctr(x + b / 2, y + 31, sub, 10.3, slt, 'Reg', b - 5)

    def done():
        """Check the vector output, then render preview and manuscript PNGs."""
        line(2, P.rect.height - 1, W - 2, P.rect.height - 1)
        doc.subset_fonts()
        doc.save(art / (key + '.pdf'), garbage=4, clean=True, deflate=True)
        dest = l / (key + '.png')
        with fitz.open(art / (key + '.pdf')) as pdf:
            page = pdf[0]
            if page.get_images():
                raise ValueError('Unexpected raster in vector PDF')
            if not all((pdf.extract_font(f[0])[-1] for f in page.get_fonts() if f[1] != 'n/a')):
                raise ValueError('Missing embedded font')
            pix = page.get_pixmap(dpi=110)
            pix.save(work / (key + '.png'))
            if full_size:
                pix = page.get_pixmap(dpi=1016)
                pix.save(dest)
            else:
                page.get_pixmap(dpi=230).save(dest)
        doc.close()

    def note(y, s):
        ctr(270, y, s, 10.3, slt, 'Itl', 530)

    def plate_1():
        # The two ledgers have separate entry populations.
        new(1, 447)
        head('A', 'Search records and preliminary routing', 5, 9, 530)
        box(6, 32, 155, f'{q.imports:,} imported rows', 'Combined search sources')
        box(185, 32, 164, f'{q.imports - q.dups:,} records', f'{q.dups:,} duplicates removed')
        box(373, 32, 161, f'{q.routed:,} routed', f'{q.abstract} set aside by abstract rule')
        arrow(162, 53, 181, 53)
        arrow(350, 53, 369, 53)
        for (x, title, value) in [(6, 'Outside priority', q.outside), (185, 'Uncertain', q.uncertain), (373, 'Clear candidates', q.clear)]:
            ctr(x + 79, 106, f'{title}  ({value:,})', 11.1)
        line(85, 85, 453, 85, blue)
        line(453, 74, 453, 85, blue)
        for x in (85, 264, 453):
            arrow(x, 85, x, 92)
        note(126, 'The search log cannot link every record to a report. The register below has a separate starting population.')
        line(4, 136, 536, 136)
        head('B', 'Report register and access to passages', 5, 145, 530)
        box(6, 171, 157, f'{q.worklist} reports tracked', f'{q.inspect} with passages', False, 48)
        box(187, 171, 164, f'{q.assigned} reports assigned', f'{q.pairs} question assignments', True, 48)
        box(374, 171, 160, f'{q.focus} reports selected', f'{q.focused_pairs} assignments retained', True, 48)
        arrow(164, 195, 183, 195)
        arrow(352, 195, 370, 195)
        for x in (85, 269, 454):
            arrow(x, 220, x, 236)
        box(6, 239, 157, f'{q.follow} tracked separately', f'{q.followread} with passages, {q.held_other} held')
        box(187, 239, 164, f'{q.avail} with passages', f'{q.held_ref} held in assigned set')
        box(374, 239, 160, f"{select['passage']} with passages", f"{select['held']} held in selected set")
        note(300, f"The {q.follow} follow-up reports were tracked separately. The focused set overlaps the passage set by {select['passage']} reports.")
        line(4, 310, 536, 310)
        head('C', f'Exposure checks in the {q.avail} assigned reports with passages', 5, 319, 530)
        box(6, 344, 157, f'{q.signals} outcome signals', f'{q.perceived} perceptions, {q.implemented} proxies', True)
        box(187, 344, 164, f'{q.leads} measurement leads', f'{q.extra} selected for follow-up')
        box(374, 344, 160, f'{q.other} other reports', 'Supplementary term search')
        r(6, 399, 528, 34, mint)
        ctr(270, 413, f'{rat} of {q.perceived} perception reports described properties of a specific scale.', 11.5, teal)
        ctr(270, 426, 'For the two implementation proxies, the relevant checks are receipt, revision and duration.', 10, slt, 'Reg')
        done()

    def plate_2():
        new(2, 498)
        head('A', 'Question assignments by access and role', 5, 9, 254)
        head('B', 'Reports retained under four rules', 278, 9, 255)
        panel('3a', 3, 28, 257, 174)
        panel('3b', 277, 28, 261, 174)
        line(269, 8, 269, 202)
        line(4, 208, 536, 208)
        head('C', 'Direct assignments before and after selection', 5, 216, 529)
        for (x, t, vv, st) in [(7, 'Across reports', acc[0], ''), (188, 'Selected reports', acc[3], ''), (369, 'After question filtering', acc[6], '')]:
            r(x, 239, 164, 34, mint if x == 369 else pale)
            ctr(x + 82, 252, t, 10.7, navy)
            ctr(x + 82, 266, f"{vv['direct']} of {vv['assignments']} assignments", 10.5, teal if x == 369 else slt)
        arrow(172, 256, 185, 256)
        arrow(353, 256, 366, 256)
        note(287, f"{acc[0]['direct'] - acc[3]['direct']} direct assignments fell outside the {acc[3]['reports']} selected reports. Filtering removed {acc[3]['direct'] - acc[6]['direct']} more within those reports.")
        line(4, 295, 536, 295)
        head('D', 'RQ3 reports with outcome signals', 5, 303, 266)
        head('E', 'Reports missed and data availability', 283, 303, 250)
        panel('11a', 3, 324, 269, 166)
        panel('11b', 284, 324, 251, 166)
        line(277, 303, 277, 488)
        done()

    def plate_3():
        new(3, 407)
        head('A', 'Time to respond to an offer', 5, 10, 322)
        panel('4a', 4, 28, 321, 72)
        head('B', 'Time to complete the work', 5, 104, 322)
        panel('4b', 4, 123, 321, 72)
        head('C', 'Rule records per report', 343, 10, 190)
        panel('4c', 343, 28, 191, 168)
        line(334, 9, 334, 195)
        line(4, 204, 536, 204)
        head('D', 'Reports meeting alternative measurement criteria', 5, 212, 321)
        panel('5a', 3, 236, 323, 166)
        head('E', 'Exposure measures', 343, 212, 190)
        panel('5b', 341, 235, 193, 85)
        line(334, 211, 334, 400)
        line(345, 326, 533, 326)
        ctr(438, 344, 'Individual and team reliability', 11.4, navy)
        ctr(438, 361, f"{int(v.TEAM['workers'])} workers in {int(v.TEAM['teams'])} teams", 10.6, slt, 'Reg')
        ctr(438, 381, f"α = {v.TEAM['alpha']:.3f}       ICC(2) = {v.TEAM['icc2']:.3f}", 12.3, teal)
        done()

    def plate_4():
        new(4, 437)
        head('A', 'Injury or accident in OSH Pulse', 5, 10, 269)
        head('B', 'Accident with sickness absence in logistics', 286, 10, 251)
        panel('6a', 3, 31, 272, 183)
        panel('6b', 284, 31, 252, 183)
        line(279, 8, 279, 211)
        line(4, 217, 536, 217)
        head('C', 'RQ3 reports with an AI component', 5, 226, 233)
        head('D', 'Perceived exertion by allocation plan', 249, 226, 286)
        panel('8a', 3, 252, 234, 173)
        panel('8b', 246, 252, 291, 173)
        line(241, 226, 241, 424)
        done()

    def plate_5():
        new(5, 345)
        head('A', 'Link the instruction to the same worker, task and period at risk', 5, 10, 531)
        for (i, (t, sub)) in enumerate([('Model output', 'Travel time estimate'), ('Issued instruction', 'Deadline sent'), ('Effective constraint', 'Time after revisions'), ('Worker outcome', 'Strain or injury')]):
            box(6 + 135 * i, 36, 123, t, sub, i == 2)
            if i < 3:
                arrow(130 + 135 * i, 57, 139 + 135 * i, 57)
        note(96, 'Record the customer estimate separately. Check who could revise the instruction and when a change took effect.')
        line(4, 107, 536, 107)
        head('B', 'Overlapping time under constraint', 5, 117, 292)
        head('C', 'Tasks with a missed check', 321, 117, 211)
        panel('10b', 3, 139, 303, 153)
        panel('10c', 318, 139, 217, 153)
        line(312, 117, 312, 287)
        (a, d) = v.INTERVALS
        total = max(a[2], d[2]) - min(a[1], d[1])
        (req, obs, miss) = [v.CHECKS[t] for t in ['required', 'observed', 'omitted']]
        r(6, 296, 528, 38, pale)
        ctr(155, 311, f'{total} of {v.WINDOW_MIN} observed minutes', 11.7, teal)
        ctr(155, 326, 'Count shared minutes once per worker.', 10.5, slt, 'Reg')
        ctr(425, 311, f'{miss} of {obs} observed tasks', 11.7, teal)
        ctr(425, 326, f'{req - obs} of {req} tasks went unobserved.', 10.5, slt, 'Reg')
        done()

    def plate_S1():
        new('S1', 390)
        head('A', 'How outcome restrictions changed retrieval within RQ3', 5, 10, 529)
        vals = [agg['rules'][key] for key in ('original', 'health', 'health_ee', 'any')]
        h0 = agg['outcomes']['health_only']
        s0 = agg['outcomes']['safety']
        for (x, lab) in [(8, 'Outcome rule'), (225, 'Total'), (283, 'Health only'), (420, 'Includes safety')]:
            tx(x, 47, lab, 'Bld', 11, navy)
        line(6, 53, 534, 53)
        for (j, (lab, rr)) in enumerate(zip(('Safety only', 'Add health outcomes', 'Add emotional exhaustion', 'Lift the outcome restriction'), vals)):
            y = 72 + 26 * j
            tx(8, y, lab, 'Reg', 11.5)
            ctr(238, y, rr['total'], 11.5)
            for (x, k, den, col) in [(283, 'health_only', h0, teal), (419, 'safety', s0, blue)]:
                r(x, y - 7, 58, 6, pale)
                num = rr[k]
                if num:
                    r(x, y - 7, 58 * num / den, 6, col)
                tx(x + 65, y, f'{num} / {den}', 'Bld', 11.4, col)
        line(6, 161, 534, 161)
        head('B', 'What the widest rule could still miss', 5, 170, 529)
        m = v.MISSED
        tx(7, 204, f"{m['no_rows']} reports lacked an archived observation. Another {m['term']} lacked a required management term.", 'Reg', 11.6, navy)
        line(6, 218, 534, 218)
        head('C', 'Retrieval by exposure pathway and scale evidence', 5, 226, 530)
        matrix = {x['group']: [int(x[a]) for a in ['total', 'original', 'extra', 'widest', 'no_row', 'no_term']] for x in inputs['overlap']}
        if matrix['specific'][0] != rat or matrix['all'][0] != h0 + s0:
            raise ValueError('Overlap totals')
        loc = [224, 273, 321, 370, 432, 503]
        for (x, h) in zip(loc, ['Total', 'Original', 'Extra', 'Widest', 'No row', 'No match']):
            ctr(x, 263, h, 10.6)
        line(6, 269, 534, 269)
        for (j, (label, k)) in enumerate([('Perception, specific scale evidence', 'specific'), ('Perception, other reports', 'other'), ('Implementation proxy', 'proxy'), ('All outcome signals', 'all')]):
            yy = 286 + j * 22
            if not j or j == 3:
                r(6, yy - 13, 528, 19, mint if j == 0 else pale)
            tx(9, yy, label, 'Bld' if j in (0, 3) else 'Reg', 10.9, teal if j == 0 else navy)
            for (x, count) in zip(loc, matrix[k]):
                ctr(x, yy, count, 11.5, teal if j == 0 else navy, 'Bld' if j in (0, 3) else 'Reg')
        note(376, 'Original plus extra gives the widest rule. The two rightmost columns explain the remaining omissions.')
        done()

    def plate_S2():
        new('S2', 222)
        for (a, title, x, ww, n) in [('A', 'Records', 5, 217, '2a'), ('B', 'Passage counts', 241, 149, '2b'), ('C', 'Technology', 403, 133, '2c')]:
            head(a, title, x, 10, ww)
            panel(n, x, 31, ww, 178)
        done()

    def plate_S3():
        new('S3', 275)
        head('A', 'Evidence attributable to an individual perception scale', 5, 10, 520)
        for (j, (lab, cc)) in enumerate([('Archived', teal), ('Added on review', blue), ('Grouped only', red), ('Outside rule', slt)]):
            x = (10, 128, 275, 419)[j]
            if j < 2:
                r(x, 40, 7, 7, cc)
            else:
                P.draw_circle((x + 3.5, 43.5), 3.5, color=cc, fill=white, width=1.2)
            tx(x + 14, 47, lab, 'Reg', 11, navy)
        for (j, (tag, lab)) in enumerate([('health_only', 'Health only'), ('safety', 'Includes safety')]):
            kinds = [a for (a, n) in enumerate(agg['design'][tag]) for _ in range(n)]
            y = 74 + j * 24
            tx(7, y, lab, 'Bld', 11)
            for (a, kind) in enumerate(kinds):
                x = 125 + a * 16
                if kind < 2:
                    r(x, y - 8, 8, 8, [teal, blue][kind])
                else:
                    P.draw_circle((x + 4, y - 4), 3.8, color=red if kind == 2 else slt, fill=white, width=1.1)
            ctr(498, y, f'{sum((k < 2 for k in kinds))} / {len(kinds)}', 11.7, teal)
        line(6, 115, 534, 115)
        head('B', 'Checks on implementation and the interpretation of counts', 5, 126, 520)
        for (j, (lab, des)) in enumerate([('Logging policy', 'Match policy dates to activation, receipt and time at risk.'), ('Cold storage', 'Check when advice took effect and whether workers could revise it.'), ('Digital functions', 'Verify which of the three activities each item covers.'), ('Monitoring checklist', 'Separate unknown answers from the confirmed absence of monitoring.')]):
            y = 163 + j * 29
            tx(7, y, lab, 'Bld', 11.2, teal if j < 2 else blue)
            tx(151, y, des, 'Reg', 11.3, navy, maxw=381)
            if j < 3:
                line(7, y + 10, 532, y + 10)
        done()

    def plate_S4():
        new('S4', 252)
        head('A', 'Burnout and perceived labour control', 5, 9, 268)
        head('B', 'Risky riding and management functions', 282, 9, 255)
        panel('7a', 4, 33, 266, 99)
        panel('7b', 281, 35, 253, 200)
        line(274, 8, 274, 241)
        line(6, 148, 263, 148)
        head('C', 'Frustration at follow-up', 5, 159, 261)
        r0 = v.CROWD
        ctr(134, 198, f"{r0['coef']}  ({r0['low']:.3f}–{r0['high']:.3f})", 14, teal)
        ctr(134, 220, f"{int(r0['n'])} crowdworkers, {r0['attrition']}% attrition", 11, slt, 'Reg')
        done()

    def plate_S5():
        new('S5', 266)
        head('A', 'Which part of a work plan changed?', 5, 10, 530)
        for (i, (lab, text)) in enumerate([('Whole plan', 'Include work transferred to another worker or to a robot.'), ('Learned input', 'Keep tasks, staffing, safety limits and override rights fixed.')]):
            y = 50 + 23 * i
            tx(8, y, lab, 'Bld', 11.6, teal if i == 1 else navy)
            tx(126, y, text, 'Reg', 11.6)
        line(4, 88, 535, 88)
        head('B', 'Participants in the speed experiment', 5, 98, 265)
        head('C', 'Mental demand in the selection task', 280, 98, 255)
        panel('9b', 5, 128, 259, 103)
        panel('9c', 278, 128, 256, 103)
        line(270, 98, 270, 231)
        note(250, 'B and C describe different experiments. Neither design isolates the contribution of the learned input.')
        done()
    for draw in (plate_1, plate_2, plate_3, plate_4, plate_5, plate_S1, plate_S2, plate_S3, plate_S4, plate_S5):
        draw()
    if len(used) != 22 or len(set(used)) != 22:
        raise ValueError('Expected 22 distinct panels')
    if overflow:
        raise ValueError(f'Text overflow: {overflow}')
    print('Composed ten figures. All text width checks passed.')
    (w / 'panel_map.csv').write_text('graphic,panel,scale\n' + ''.join((','.join(map(str, a)) + '\n' for a in log)), encoding='utf8')
if __name__ == '__main__':
    compose(Path(sys.argv[1]), sys.argv[2], '--print' in sys.argv)
