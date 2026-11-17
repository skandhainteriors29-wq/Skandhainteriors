"""Build tools/data/products.json from the client's 28 renamed catalogues.

New families come from tools/data/new_catalog.json (written by addfam.py / addgal.py).
Families whose photos already existed on the site are pulled from the previous products.json
(tools/data/products_v1.json) so their photos and colour names are kept.
Run: python3 tools/ingest/make_products.py
"""
import json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
NEW = json.load(open(os.path.join(ROOT, 'tools', 'data', 'new_catalog.json'), encoding='utf-8'))
OLD = {p['id']: p for p in json.load(open(os.path.join(ROOT, 'tools', 'data', 'products_v1.json'), encoding='utf-8'))['products']}

NOTES = {}   # design-level details shown under a design name (e.g. plant height and pot), keyed by family id
def from_new(fid, group=None):
    f = NEW[fid]; ds = f['designs']
    if any(d.get('note') for d in ds): NOTES[fid] = [d.get('note', '') for d in ds]
    gr = [(d.get('group', '') if group == 'field' else group(d['name'])) if group else '' for d in ds]
    return ([d['name'] for d in ds], [d['image'] for d in ds], gr, [g['image'] for g in f.get('gallery', [])])

def from_old(ids_groups):
    names, imgs, groups, gal = [], [], [], []
    for oid, g in ids_groups:
        o = OLD[oid]; ci = o.get('colourImages') or []
        names += o['colours']; imgs += ci; groups += [g] * len(ci)
        gal += [i for i in o['slideImages'] if i not in ci][:2]
    return names, imgs, groups, gal

first = lambda n: n.split(' ')[0]
def pu_group(n):
    for s in ('Grovastone Mirror', 'Stone Forge Mirror', 'Fluted Wings', 'Fluid Stone', 'Stone Forge'):
        if n.startswith(s): return s
    return first(n)
def vg_group(n):
    return 'Half panel 50 × 100 cm' if n.startswith('Half Panel') else ('Artificial trellis' if n.startswith('Trellis') else 'Vertical garden mat 1 m × 1 m')
def gm_group(n):
    return 'Acrylic tiles' if n.endswith('Acrylic') else 'Mirror tiles'
def upvc_group(n):
    return 'Louver profiles' if n.endswith('Louver') else 'Laminate finishes'

F = []   # (id, name, collection, material, size, summary, description, specs, features, designs-tuple)
def fam(id, name, coll, material, size, summary, description, specs, features, designs):
    F.append(dict(id=id, name=name, category=coll, material=material, size=size, summary=summary, description=description, specs=specs, features=features, d=designs))

# ---------------- Wall panels
fam('charcoal-panels', 'Charcoal Panels', 'wall', 'Charcoal-core PS panel with vinyl foil', '1 ft × 9.5 ft, 1 ft × 8 ft, 10 in × 9.5 ft, 4.75 in × 8 ft',
    'Charcoal panels and louvers for feature walls in over 100 wood, stone, marble and metallic finishes.',
    'One family, four formats: 1 ft wide groove panels with engraved metal lines for jointless walls (9.5 ft and 8 ft heights), extra-wide 10 inch louvers with less overlapping, and the classic 4.75 inch louver collection. Water proof, termite and borer proof, and quick to install.',
    [['Formats', 'Groove panel 1 ft × 9.5 ft · Groove panel 1 ft × 8 ft · Wide louver 10 in × 9.5 ft · Louver 4.75 in × 8 ft'], ['Finishes', 'Wood, stone, marble and metallic']],
    ['Four panel formats in one family', 'Engraved metal groove options', 'Water proof', 'Termite and borer proof', 'Quick installation'],
    from_old([('groove-panel-9ft', 'Groove panel 1 ft × 9.5 ft'), ('groove-panel-8ft', 'Groove panel 1 ft × 8 ft'), ('louver-wide-10in', 'Wide louver 10 in × 9.5 ft'), ('louver-master-8ft', 'Louver 4.75 in × 8 ft')]))
fam('coloured-charcoal-panels', 'Coloured Charcoal Panels', 'wall', 'Charcoal-core PS panel with coloured laminate', '6 in × 9.5 ft',
    'Sleek coloured charcoal panels in 40 solid colours for bold feature walls.',
    'Slim 6 inch × 9.5 ft panels in 40 colours, from deep teal and emerald to blush pink, terracotta and charcoal. Laminated, water proof and quick to install, with very little overlapping or wastage.',
    [['Width', '6 inches'], ['Height', '9.5 ft'], ['Coverage per panel', '4.75 sq ft'], ['Colours', '40']],
    ['40 solid colours', 'Laminated finish', 'Water proof', 'Less wastage', 'Quick installation'],
    from_old([('louver-coloured-6in', '')]))
fam('pvc-fluted-panels', 'PVC Fluted Panels', 'wall', 'PVC', '1 ft × 10 ft and 1 ft × 12 ft',
    'Fluted PVC wall panels in 51 wood, marble and solid finishes, in fine, medium and wide groove styles.',
    'Fluted PVC panels give walls a modern ribbed look. Choose fine, medium or wide grooves in rich wood grains, white and black marbles, solid colours and gold leaf. Available in 10 ft and 12 ft lengths.',
    [['Sizes', '1 × 10 ft and 1 × 12 ft'], ['Designs', '51']],
    ['Fine, medium and wide groove styles', 'Wood, marble and solid finishes', 'Water proof and termite proof', 'Easy to clean'],
    from_new('pvc-fluted-panels'))
fam('pvc-fluted-panels-gold-line', 'PVC Fluted Panels Gold Line', 'wall', 'PVC with metallic inlay lines', '1 ft × 10 ft and 1 ft × 12 ft',
    'Fluted PVC panels with gold and rose gold inlay lines, in 34 wood, marble and solid finishes.',
    'The fluted panel range with a thin gold or rose gold line set into every groove. A premium choice for TV walls, headboards, reception walls and lobbies. Available in 10 ft and 12 ft lengths.',
    [['Sizes', '1 × 10 ft and 1 × 12 ft'], ['Designs', '34']],
    ['Gold and rose gold inlay lines', 'Wood, marble and solid finishes', 'Water proof and termite proof', 'Easy to clean'],
    from_new('pvc-fluted-panels-gold-line'))
fam('pvc-7d-fluted-panels', 'PVC 7D Fluted Panels', 'wall', 'PVC fluted louvers with printed artwork', '5 ft × 10 ft artwork',
    'Fluted louver walls printed with 51 artwork designs: Buddha, Krishna, peacocks, horses, trees and abstract art.',
    'Each 7D design is a full 5 ft × 10 ft artwork printed across fluted louvers, so the picture shifts with your viewing angle. Choose from spiritual art, wildlife, florals, figures and abstract designs for living rooms, pooja rooms, lobbies and offices.',
    [['Artwork size', '5 ft width × 10 ft height'], ['Designs', '51']],
    ['Full-wall artwork', '3D depth from the fluted surface', 'Spiritual, nature and abstract themes', 'Water proof'],
    from_new('pvc-7d-fluted-panels'))
fam('pvc-heavy-metallic-panels', 'PVC Heavy Metallic Panels', 'wall', 'PVC with brushed metallic finish', '16 in × 10 ft',
    'Heavy PVC panels with a brushed metallic finish in platinum gold, metallic grey, gold, rose gold and silver.',
    'Wide 16 inch panels with a brushed metallic surface, used for columns, rafters, lift lobbies and premium office walls.',
    [['Size', '16 in × 10 ft'], ['Colours', '5']],
    ['Brushed metallic look', 'Wide 16 inch panel', 'Water proof', 'Easy to clean'],
    from_new('pvc-heavy-metallic-panels'))
fam('pu-panels', 'PU Panels', 'wall', 'PU (polyurethane) stone panel', '2 × 4 ft (most designs)',
    'Lightweight PU 3D stone panels in 12 designs and 53 colour options, including mirror-inlay styles.',
    'PU panels look like carved stone but are light, water proof, fire resistant, termite proof and exterior grade. Designs include Feather, Fluted Wings, Crystawave, Lineacurve, Fluid Stone, Novapetal, Prismora, Grovastone, Orbix, Stone Forge and Striamax, several with mirror inlays.',
    [['Size', '24 × 48 in for most designs (Feather 8 × 36 in, Striamax 2 × 8 ft and 2 × 9.5 ft)'], ['Designs', '12'], ['Colour options', '53']],
    ['Light weight', 'Water proof', 'Fire resistant', 'Termite proof', 'Exterior grade'],
    from_new('pu-panels', pu_group))
fam('3d-pvc-panels', '3D PVC Panels', 'wall', 'PVC', '20 × 20 in',
    '3D PVC wall panels in 27 designs, with or without acrylic inlay, including imported golden and platina tiles.',
    'Sculpted 20 × 20 inch 3D panels for feature walls. Most designs come in white, champagne gold, dark wooden, grey and other finishes, with or without an acrylic or mirror inlay. The imported range adds premium golden and platina glossy tiles.',
    [['Size', '20 × 20 in'], ['Designs', '27'], ['Options', 'With or without acrylic inlay']],
    ['Many finishes per design', 'Acrylic inlay option', 'Light and easy to fix', 'Water proof'],
    from_new('3d-pvc-panels'))
fam('wpc-pastel-panels', 'WPC Pastel Panels', 'wall', 'WPC', '6 in × 9.5 ft',
    'Pastel fluted WPC panels in butterfly blue, soft white, mint green, ivory and slate grey.',
    'Soft pastel fluted panels for feature walls and living spaces, 6 inch wide and 9.5 ft long. Termite resistant and water proof.',
    [['Width', '6 inches'], ['Height', '9.5 ft'], ['Colours', '5']],
    ['Soft pastel colours', 'Fluted texture', 'Termite resistant', 'Water proof'],
    from_old([('pastel-fluted-panel', '')]))

# ---------------- Marble and mosaic sheets
fam('uv-marble-sheet', 'UV Marble Sheet', 'sheets', 'Self-adhesive UV-coated sheet', 'Sheet',
    'Self-adhesive UV marble sheets in 33 designs: blue, black, white, green, pink and floral marbles.',
    'A glossy, marble-look sheet that sticks straight onto walls, columns and furniture. Glossy finish, easy to clean, water resistant and a premium look at a fraction of the cost of stone.',
    [['Designs', '33'], ['Finish', 'Glossy UV']],
    ['Self-adhesive', 'Glossy finish', 'Easy to clean', 'Water resistant'],
    from_new('uv-marble-sheet'))
fam('uv-marble-sheet-gold-foil', 'UV Marble Sheet Gold Foil', 'sheets', 'Self-adhesive UV-coated sheet with gold foil', '4 ft × 2.8 m',
    'Self-adhesive UV marble sheets with gold foil detailing, in 30 designs.',
    'The gold foil collection adds metallic gold veins, waves and leaves to marble-look sheets, for luxury living rooms, bedrooms and reception walls.',
    [['Size', '4 ft × 2.8 m'], ['Pack', '12 rolls per box'], ['Designs', '30']],
    ['Gold foil detailing', 'Self-adhesive', 'Water proof', 'Easy to clean'],
    from_new('uv-marble-sheet-gold-foil'))
fam('uv-marble-sheet-metal-colour', 'UV Marble Sheet Metal Colour', 'sheets', 'Self-adhesive UV metal sheet', '4 ft × 2.8 m',
    'Self-adhesive UV metal sheets in gold, champagne and copper mosaic, stripe, weave and hammered textures.',
    'Metallic sheets that bring a mosaic or hammered-metal look to walls and columns without tiling. Premium quality, UV resistant, water resistant, and easy to cut and install.',
    [['Size', '4 ft × 2.8 m'], ['Designs', '12']],
    ['Metallic finishes', 'UV resistant', 'Water resistant', 'Easy to cut and install'],
    from_new('uv-marble-sheet-metal-colour'))
fam('glass-mosaic-tiles', 'Glass Mosaic Tiles', 'sheets', 'Self-adhesive mirror and acrylic tiles', '200 × 300 mm and 300 × 300 mm',
    'Self-adhesive mirror and acrylic mosaic tiles in silver, gold, rose gold and copper, in 41 patterns.',
    'Peel-and-stick mirror tiles and acrylic tiles in diamond, checker, triangle, 3D cube, brick, harlequin, star, stripe, bevel and zigzag patterns. Ideal for feature walls, bars, dressing areas and shop interiors.',
    [['Tile sizes', '200 × 300 mm and 300 × 300 mm'], ['Patterns', '41']],
    ['Self-adhesive', 'Mirror and acrylic options', 'Silver, gold, rose gold and copper', 'No grouting needed'],
    from_new('glass-mosaic-tiles', gm_group))

# ---------------- Ceiling
fam('3d-ceiling-pvc-panels', '3D Ceiling PVC Panels', 'ceiling', 'PVC', 'Ceiling tile',
    'Decorative 3D PVC ceiling tiles in 66 designs: antique, patina, gold, silver, pearl and coloured finishes.',
    'Embossed ceiling tiles that turn a plain ceiling into a feature, in antique, patina, rustic tin, gold, silver, pearl and bright coloured finishes. Suitable for homes, restaurants, hotels and shops.',
    [['Designs', '66']],
    ['Embossed 3D designs', 'Light weight', 'Water resistant', 'Easy to install'],
    from_new('3d-ceiling-pvc-panels'))
fam('pvc-baffle-ceiling-panels', 'PVC Baffle Ceiling Panels', 'ceiling', 'PVC', '50 × 60 mm, 10 ft length',
    'PVC baffle ceiling panels for linear ceilings in teak, pine wood, grey and dark walnut.',
    'Baffles create linear ceiling designs with the warmth of wood and the durability of PVC. They hang from an aluminium carrier and suit halls, offices, lounges, lobbies and retail spaces. Spacing and arrangement can be customised.',
    [['Profile', '50 × 60 mm'], ['Length', '10 ft'], ['Colours', '4']],
    ['Elegant wood finish', 'Light weight and durable', 'Moisture and termite resistant', 'Easy installation, low maintenance'],
    from_new('pvc-baffle-ceiling-panels'))
fam('soffit-panels', 'Soffit Panels', 'ceiling', 'PVC soffit panel', '12 in × 9.5 ft',
    'Wood-finish soffit panels for ceilings and walls, with matching trims, in 6 timber shades.',
    'Soffit panels give ceilings, porches and balconies a warm timber finish. Water proof, scratch resistant, low maintenance and quick to fix with click installation.',
    [['Width', '12 inches'], ['Height', '9.5 ft'], ['Colours', '6']],
    ['Natural wood look', 'Water proof', 'Scratch resistant', 'Click installation'],
    from_old([('soffit-ceiling-panel', '')]))

# ---------------- Exterior
fam('exterior-panels', 'Exterior Panels', 'exterior', 'Composite exterior cladding', '115–136 mm × 9 ft',
    'Composite exterior cladding louvers, siding boards and L-profile trims in natural timber finishes.',
    'Exterior panels give facades, soffits and outdoor feature walls a natural timber look. Choose louvers in XL, 5 slat and 3 slat styles, siding boards and matching L-profile corner trims.',
    [['Formats', 'Louver XL · Louver 5 slat · Louver 3 slat · Siding board · L-profile trim'], ['Length', '9 ft']],
    ['Natural timber finishes', 'For facades and soffits', 'Weather resistant', 'Matching corner trims'],
    from_old([('cladding-louvers-xl', 'Louver XL 136 mm'), ('cladding-louvers-5-slat', 'Louver 5 slat 115 mm'), ('cladding-louvers-3-slat', 'Louver 3 slat 115 mm'), ('cladding-siding-boards', 'Siding board 115 mm'), ('cladding-l-profile', 'L-profile corner trim')]))
fam('wpc-exterior-panels', 'WPC Exterior Panels', 'exterior', 'WPC (wood plastic composite)', '8 in × 9.5 ft',
    'WPC exterior louvre panels for facades and elevations in four wood tones.',
    'WPC louvre panels made for facades, elevations, pergolas and outdoor feature walls. Termite resistant and waterproof.',
    [['Width', '8 inches'], ['Height', '9.5 ft'], ['Colours', '4']],
    ['Made for outdoor use', 'Termite resistant', 'Water proof', 'Low maintenance'],
    from_old([('wpc-exterior-panel', '')]))
fam('wpc-hollow-tube', 'WPC Hollow Tube', 'exterior', 'WPC (wood plastic composite)', '10 × 5 cm and 5 × 5 cm, 9.5 ft',
    'WPC hollow tubes for room partitions, jaali screens and ceiling baffles in teak and dark walnut.',
    'Hollow WPC tubes for room partitions, jaali screens, feature walls and ceiling baffles. Available in 10 × 5 cm and 5 × 5 cm sections, 9.5 ft long, with an easy-locking connector for secure fitting.',
    [['Sections', '10 × 5 cm and 5 × 5 cm'], ['Length', '9.5 ft'], ['Colours', 'Teak, Dark Walnut']],
    ['Easy-locking connector', 'Water proof and termite proof', 'Strong and light', 'Indoor and outdoor use'],
    from_new('wpc-hollow-tube'))

# ---------------- Flooring and garden
fam('carpet-collection', 'Carpet Collection', 'garden', '100% polypropylene, solution dyed', 'Wall-to-wall roll',
    'Wall-to-wall loop pile carpets in five patterns (Coastal, Titan, Fort, Remix, Marigold) and 25 colours.',
    'Solution-dyed polypropylene carpets for offices, hotels, conference rooms and homes. Coastal, Titan, Fort, Remix and Marigold patterns, each in several colours.',
    [['Fibre', '100% polypropylene'], ['Construction', 'Scroll loop pile (tip sheared for Fort and Remix)'], ['Pile height', '3.5 to 7 mm depending on pattern'], ['Colours', '25']],
    ['Solution dyed', 'Five patterns', 'Office and home use', 'Wall-to-wall rolls'],
    from_new('carpet-collection', first))
fam('artificial-grass', 'Artificial Grass', 'garden', 'PP + PE artificial turf', '25, 35, 40 and 50 mm pile',
    'Artificial grass turf in 25, 35, 40 and 50 mm pile heights, in green and mixed green.',
    'A lush lawn that needs no watering or mowing, for gardens, terraces, balconies, play areas and events. The 50 mm option has a special hard green backing.',
    [['Pile heights', '25 mm, 35 mm, 40 mm, 50 mm'], ['Material', 'P.P. + P.E.']],
    ['No watering or mowing', 'Soft natural feel', 'For indoor and outdoor use', 'Easy installation'],
    from_new('artificial-grass'))
fam('vertical-garden', 'Vertical Garden', 'garden', 'Artificial foliage mats', '1 m × 1 m and 50 × 100 cm',
    'Artificial vertical garden mats in 40 designs, plus half panels and expandable trellis.',
    'Green walls with no watering, pruning or sunlight needed. Use them to hide damaged walls or boring facades, as photo backdrops or as a calming green feature. Mats are 1 m × 1 m (10.76 sq ft), with 50 × 100 cm half panels and artificial trellis also available.',
    [['Mat size', '1 m × 1 m (10.76 sq ft)'], ['Half panel', '50 × 100 cm'], ['Designs', '48']],
    ['No watering or maintenance', 'Indoor and outdoor use', 'Mats, half panels and trellis', 'Easy to fix'],
    from_new('vertical-garden', vg_group))

# ---------------- Decor and profiles
fam('upvc-profile', 'UPVC Profile', 'decor', 'UPVC furniture profile board', 'Board',
    'UPVC furniture profile boards in 111 wood, marble, stone, solid and louver finishes.',
    'UPVC profile boards for kitchens, wardrobes, TV units and wall cladding. Water proof and termite proof, in wood grains, marbles, terrazzo, agate, solid colours and fluted louver profiles.',
    [['Finishes', '111'], ['Use', 'Kitchens, wardrobes, TV units, wall cladding']],
    ['Water proof', 'Termite proof', 'Wood, marble and solid finishes', 'Louver profiles available'],
    from_new('upvc-profile', upvc_group))
fam('wall-decor', 'Wall Decor', 'decor', 'Wallpaper', 'Roll',
    'Designer wallpaper with floral, abstract and gold highlights in 17 colourways.',
    'Silk-finish designer wallpaper for bedrooms, living rooms and feature walls, in floral, leaf and abstract patterns with gold highlights.',
    [['Format', 'Roll'], ['Colourways', '17']],
    ['Designer patterns', 'Gold highlights', 'For feature walls'],
    from_old([('designer-wallpaper', '')]))
fam('wall-mounting', 'Wall Mounting', 'decor', 'High-grade charcoal moulding, paintable', '8 ft length',
    'Wall mouldings in Even and Classic profiles from 22 to 65 mm, for panelled and accent walls.',
    'Mouldings for single-layer, multi-layer and panelled walls, doors, cabinetry and abstract designs. 100% paintable, supplied in 8 ft lengths, in the Even series (22, 30, 38 mm) and Classic series (22, 30, 38, 45, 65 mm).',
    [['Length', '8 ft'], ['Even series', '22, 30, 38 mm'], ['Classic series', '22, 30, 38, 45, 65 mm']],
    ['100% paintable', 'Even and Classic profiles', 'For walls, doors and cabinets'],
    from_new('wall-mounting'))

# ---------------- New catalogues (November)
fam('wpc-panel-24mm', 'WPC Panel – 24mm', 'wall', 'WPC (wood plastic composite)', '6 in × 9.5 ft, 24 mm thick',
    'Fluted WPC wall panels, 24 mm thick, 6 in × 9.5 ft, in 16 wood, marble, solid and gold finishes.',
    'A thick, solid fluted WPC wall panel with a deep texture, for feature walls, TV walls, bedrooms and reception areas. Standard size 6 in × 9.5 ft, 24 mm thick.',
    [['Size', '6 in × 9.5 ft'], ['Thickness', '24 mm'], ['Designs', '16']], ['100% termite resistant', '100% water proof', 'Fire retardant', 'Sound proof', 'High strength', 'Light weight', 'Long lifespan', 'Recyclable'], from_new('wpc-panel-24mm'))
fam('wpc-panel-15mm', 'WPC Panel – 15mm', 'wall', 'WPC (wood plastic composite)', '8 in × 9.5 ft, 15 mm thick',
    'Fluted WPC wall panels, 15 mm thick, 8 in × 9.5 ft, in 4 wood and solid finishes.',
    'A wider, slimmer fluted WPC wall panel for feature walls and wall cladding. Standard size 8 in × 9.5 ft, 15 mm thick.',
    [['Size', '8 in × 9.5 ft'], ['Thickness', '15 mm'], ['Designs', '4']], ['100% termite resistant', '100% water proof', 'Fire retardant', 'Sound proof', 'High strength', 'Light weight', 'Long lifespan', 'Recyclable'], from_new('wpc-panel-15mm'))
fam('wpc-rws-series', 'WPC RWS Series', 'wall', 'WPC (wood plastic composite)', '6.5 in × 9.5 ft, 17 mm thick',
    'Fine-fluted WPC wall panels, 17 mm thick, 6.5 in × 9.5 ft, in 16 wood, marble and solid finishes.',
    'A fine, closely fluted WPC wall panel for living rooms, TV walls, staircases and lobbies. Standard size 6.5 in × 9.5 ft, 17 mm thick.',
    [['Size', '6.5 in × 9.5 ft'], ['Thickness', '17 mm'], ['Designs', '16']], ['100% termite resistant', '100% water proof', 'Fire retardant', 'Sound proof', 'High strength', 'Light weight', 'Long lifespan', 'Recyclable'], from_new('wpc-rws-series'))
fam('partition-panels', 'Partition Panels', 'partition', 'Interlocking partition panel', '1.3 × 9.5 ft, 26 mm thick',
    'Interlocking partition panels, 26 mm thick, 1.3 × 9.5 ft, in teak wood, pine, grey oak, white and walnut.',
    'Partition panels with an interlocking system for seamless joints and easy installation, used to create cabins, meeting rooms and room dividers in offices, cafes and homes. Standard size 1.3 × 9.5 ft, 26 mm thick.',
    [['Size', '1.3 × 9.5 ft'], ['Thickness', '26 mm'], ['Colours', '5']], ['Interlocking system', 'Seamless joints', 'Easy installation', 'Strong and light'], from_new('partition-panels'))
fam('artificial-plants', 'Artificial Plants', 'plants', 'Artificial plants and trees', 'Heights as listed per design',
    'Artificial plants and trees in 136 designs: potted plants, tall trees and large flowering and bonsai trees.',
    'Lifelike artificial plants and trees for homes, offices, hotels, showrooms and lobbies, with no watering or sunlight needed. Each design shows its catalogue code, height and whether a pot is included. Custom sizes on request.',
    [['Designs', '136'], ['Heights', 'From 1.5 ft to 12 ft, listed per design']], ['No watering or sunlight needed', 'Potted plants, tall trees and bonsai trees', 'Height listed for every design', 'Custom sizes on request'],
    from_new('artificial-plants', 'field'))

fam('hpl-panels', 'HPL Panels', 'hpl', 'Exterior grade compact laminate (HPL)', '1220 × 2440 mm, 6 mm and 10 mm thick',
    'Exterior grade HPL compact laminate panels, 1220 × 2440 mm, in 33 wood, stone, marble and solid colours.',
    'High-pressure compact laminate panels for exterior cladding of homes, shops, offices, malls, hotels and hospitals. UV protected so colours do not fade in direct sunlight, and resistant to weather, moisture, impact, graffiti and termites. Fixed with rivets on an aluminium frame or with panel adhesive.',
    [['Size', '1220 × 2440 mm'], ['Thickness', '6 mm and 10 mm'], ['Grade', 'Exterior grade compact laminate'], ['Designs', '33']],
    ['UV resistant', 'Weather and moisture resistant', 'Impact and abrasion resistant', 'Graffiti resistant', 'Termite resistant', 'Riveted or adhesive fixing'],
    from_new('hpl-panels'))

# product-type category and where each product is used (wording from the client's PDFs)
CATMAP = {'pvc-fluted-panels': 'wall', 'pvc-fluted-panels-gold-line': 'wall', 'wpc-panel-24mm': 'wall', 'wpc-panel-15mm': 'wall', 'wpc-rws-series': 'wall',
          'charcoal-panels': 'louvers', 'coloured-charcoal-panels': 'louvers', 'pu-panels': 'pu', '3d-pvc-panels': '3d', 'pvc-7d-fluted-panels': '7d',
          'pvc-heavy-metallic-panels': 'metallic', 'wpc-pastel-panels': 'pastel',
          'uv-marble-sheet': 'marble', 'uv-marble-sheet-gold-foil': 'marble', 'uv-marble-sheet-metal-colour': 'marble', 'glass-mosaic-tiles': 'mosaic',
          '3d-ceiling-pvc-panels': 'ceiling', 'pvc-baffle-ceiling-panels': 'ceiling', 'soffit-panels': 'ceiling', 'artificial-plants': 'plants',
          'partition-panels': 'partition', 'upvc-profile': 'upvc', 'wall-mounting': 'mouldings', 'wall-decor': 'wallpaper', 'carpet-collection': 'carpet',
          'hpl-panels': 'hpl', 'exterior-panels': 'cladding', 'wpc-exterior-panels': 'wpcext', 'wpc-hollow-tube': 'tubes', 'artificial-grass': 'grass', 'vertical-garden': 'vgarden'}
_W = ['Living room', 'TV wall', 'Bedroom', 'Office', 'Reception']
APPS = {'wall': _W, 'louvers': _W, 'pu': ['Feature wall', 'Living room', 'Lobby', 'Office'], '3d': ['Feature wall', 'Living room', 'Lobby', 'Office'], '7d': ['Living room', 'Pooja room', 'Lobby', 'Office'],
        'metallic': ['Columns', 'Lift lobby', 'Office', 'Feature wall'], 'pastel': ['Feature wall', 'Living room', 'Bedroom'],
        'marble': ['Feature wall', 'Columns', 'Living room', 'Bedroom', 'Shop interiors'], 'mosaic': ['Feature wall', 'Bar', 'Dressing area', 'Shop interiors'],
        'ceiling': ['Ceiling', 'Living room', 'Office', 'Restaurant'], 'tubes': ['Room partition', 'Jaali screen', 'Ceiling baffle'], 'plants': ['Living room', 'Office', 'Hotel', 'Showroom', 'Lobby'], 'partition': ['Office cabins', 'Meeting rooms', 'Cafes', 'Room dividers'],
        'upvc': ['Kitchen', 'Wardrobe', 'TV unit', 'Wall cladding'], 'mouldings': ['Panelled walls', 'Bedroom', 'Living room', 'Doors'], 'wallpaper': ['Feature wall', 'Bedroom', 'Living room'],
        'carpet': ['Office', 'Conference room', 'Hotel', 'Home'], 'cladding': ['Facade', 'Elevation', 'Soffit'], 'wpcext': ['Facade', 'Elevation', 'Pergola', 'Partition'],
        'grass': ['Lawn', 'Terrace', 'Balcony', 'Play area'], 'hpl': ['Facade', 'Shop front', 'Elevation', 'Commercial buildings'], 'vgarden': ['Green wall', 'Terrace', 'Balcony', 'Office']}
APPS_ONE = {'pvc-baffle-ceiling-panels': ['Ceiling', 'Office', 'Lobby', 'Hall'], 'soffit-panels': ['Ceiling', 'Porch', 'Balcony', 'Office'],
            'wpc-hollow-tube': ['Room partition', 'Jaali screen', 'Ceiling baffle', 'Feature wall']}
for f in F:
    f['category'] = CATMAP[f['id']]; f['applications'] = APPS_ONE.get(f['id']) or APPS[f['category']]
SEGMENT = {k: 'Interior' for k in ('tubes', 'wall', 'louvers', 'pu', '3d', '7d', 'metallic', 'pastel', 'marble', 'mosaic', 'ceiling', 'plants', 'partition', 'upvc', 'mouldings', 'wallpaper', 'carpet')}
SEGMENT.update({k: 'Exterior' for k in ('hpl', 'cladding', 'wpcext', 'grass', 'vgarden')})
SUBCAT = {'wall': 'Wall Panels', 'louvers': 'Louvers', 'pu': 'PU Panels', '3d': '3D Panels', '7d': '7D Panels', 'metallic': 'Metallic Panels', 'pastel': 'Pastel Panels',
          'marble': 'Marble Sheets', 'mosaic': 'Mosaic', 'ceiling': 'Ceiling Panels', 'plants': 'Artificial Plants', 'partition': 'Partition Panels', 'upvc': 'UPVC Profiles',
          'mouldings': 'Mouldings', 'tubes': 'WPC Hollow Tubes', 'wallpaper': 'Wallpaper', 'carpet': 'Carpets', 'hpl': 'HPL Panels', 'cladding': 'Exterior Cladding', 'wpcext': 'WPC Exterior',
          'grass': 'Artificial Grass', 'vgarden': 'Vertical Garden'}
def related_ids(f, all_, n=4):
    """Same subcategory first, then the same application (Interior / Exterior). Never crosses applications; returns fewer rather than unrelated."""
    same = [g['id'] for g in all_ if g['id'] != f['id'] and g['category'] == f['category']]
    side = [g['id'] for g in all_ if g['id'] != f['id'] and g['category'] != f['category'] and SEGMENT[g['category']] == SEGMENT[f['category']]]
    return (same + side)[:n]
for f in F:
    f['application'] = SEGMENT[f['category']]; f['subcategory'] = SUBCAT[f['category']]
for f in F:
    f['related'] = related_ids(f, F)
out = []
for f in F:
    names, imgs, groups, gal = f.pop('d')
    assert len(names) == len(imgs) == len(groups), f['id']
    for i in imgs + gal: assert os.path.exists(os.path.join(ROOT, i)), i
    f.update(colours=names, colourImages=imgs, groups=groups, slideImages=gal + imgs)
    if f['id'] in NOTES: f['notes'] = NOTES[f['id']]
    out.append(f)
json.dump({'products': out}, open(os.path.join(ROOT, 'tools', 'data', 'products.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'families,', sum(len(f['colours']) for f in out), 'designs')
for f in out: print('  %-32s %4d' % (f['name'], len(f['colours'])))
