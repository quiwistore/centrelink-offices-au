"""Recuperacion dic 2026: saca el telefono "13 24 68" (sin fuente; no figura en ningun directorio de lineas) de home, contacto,
about, indices y footer, y pone CTAs internos. Idempotente. Uso: python3 research/parche_paginas.py"""
from pathlib import Path
R = Path(__file__).parent.parent
TELQ = "<a href={`tel:${site.centrelink_phone.replace(/\\s+/g, '')}`}>{site.centrelink_phone}</a>"
MEDQ = "<a href={`tel:${site.medicare_phone.replace(/\\s+/g, '')}`}>{site.medicare_phone}</a>"
LINEAS = '<a href="/guides/centrelink-call-wait-times/#phone-lines">Which line to call</a>'
falt = []
def P(f, pares):
    p = R / f; s = p.read_text()
    for a, b in pares:
        if a in s: s = s.replace(a, b)
        elif b not in s: falt.append((f, a[:70]))
    p.write_text(s)

P('src/pages/index.astro', [
    ("Find your local centre with address, opening hours, phone, services, and map. All ${site.total_centres} locations across ${site.total_states} states and territories.",
     "Addresses, opening hours, how busy each centre is and local payment figures from official data. ${site.total_centres} centres across ${site.total_states} states and territories."),
    ("Address, opening hours, phone, services, and map for every centre.", "Addresses, opening hours and how busy each centre is, from Services Australia's own figures."),
    ("""        <a href={`tel:${site.centrelink_phone.replace(/\\s+/g, '')}`} class="btn-ghost">
          <i class="fas fa-phone"></i> Call Centrelink {site.centrelink_phone}
        </a>""", """        <a href="/guides/how-to-book-centrelink-appointment/" class="btn-ghost">
          <i class="fas fa-calendar-check"></i> How to book an appointment
        </a>
        <a href="/guides/centrelink-call-wait-times/" class="btn-ghost">
          <i class="fas fa-clock"></i> Phone wait by line
        </a>"""),
    ('<h2>Browse by state or territory</h2>', '<h2 id="states">Browse by state or territory</h2>'),
    ('but always verify critical details by calling the centre directly.', 'but always check critical details on the official Find us locator.'),
    ('Phone numbers and online services links are kept current. Because some centres may have moved or changed hours, <strong>always call {site.centrelink_phone}</strong> to confirm before visiting.',
     'Visitor numbers come from Services Australia\'s quarterly operational data (July–September 2026) and payment figures from the Department of Social Services (September 2026). Centres can move or change hours, so check the official <a href="https://www.servicesaustralia.gov.au/find-us">Find us</a> locator before visiting.'),
    ("<p>The Centrelink general line is <a href={`tel:${site.centrelink_phone.replace(/\\s+/g, '')}`}><strong>{site.centrelink_phone}</strong></a> for most payments. For Medicare it's <a href={`tel:${site.medicare_phone.replace(/\\s+/g, '')}`}><strong>{site.medicare_phone}</strong></a>. Different payments have different dedicated lines — these are listed in the relevant guides. Calling from overseas: <strong>+61 13 24 68</strong>.</p>",
     '<p>Centrelink has no single general number: each payment type has its own line (for example Employment services or Families), and Medicare has a separate line. See the <a href="/guides/centrelink-call-wait-times/#phone-lines">list of lines and their average wait</a>.</p>'),
])
P('src/pages/contact.astro', [
    ('For Centrelink enquiries, call 13 24 68. For data corrections', 'For Centrelink enquiries use the official Services Australia lines. For data corrections'),
    ('<li><strong>Centrelink (general)</strong>: ' + TELQ + '</li>', '<li><strong>Centrelink phone lines</strong>: each payment has its own line. ' + LINEAS + '</li>'),
    ('        <li><strong>Medicare</strong>: ' + MEDQ + '</li>\n', ''),
    ('        <li><strong>Calling from overseas</strong>: +61 13 24 68</li>\n', ''),
])
P('src/pages/about.astro', [
    ('Every centre has its own page with address, opening hours, coordinates, embedded map, services offered, and contact details.', 'Centre pages add figures you will not find on the official locator: how many visitors each centre serves, how many leave before being seen, and how many people in its council area receive each payment.'),
    ('practical guides on common Services Australia trámites', 'practical guides on common Services Australia tasks'),
    ('<p>Phone numbers (Centrelink {site.centrelink_phone}, Medicare {site.medicare_phone}), service descriptions, and online portal links are kept current. Because individual centres may have moved, changed hours, or closed since the dataset was published, <strong>we always recommend calling the centre before visiting</strong>.',
     '<p>Visitor numbers and phone wait times come from the <a href="https://data.gov.au/data/dataset/services-australia-service-delivery-quarterly-operational-data" rel="noopener">Services Australia Service Delivery quarterly operational data</a> (July 2025 – September 2026). Payment recipient counts come from the <a href="https://www.data.gov.au/data/dataset/dss-payment-demographic-data" rel="noopener">DSS Benefit and Payment Recipient Demographics</a> (September 2026), and council areas from ABS boundaries. Because centres may move or change hours, <strong>check the official locator before visiting</strong>.'),
    ('we openly disclose the age of the underlying dataset and recommend phone verification.', 'every figure shows its source and period.'),
])
for f in ('src/pages/guides/index.astro', 'src/pages/services/index.astro'):
    P(f, [('<dt>Centrelink</dt>\n            <dd>' + TELQ + '</dd>', '<dt>Phone lines</dt>\n            <dd>' + LINEAS + '</dd>'),
          ('<dt>Centrelink line</dt>\n            <dd>' + TELQ + '</dd>\n            <dt>Medicare line</dt>\n            <dd>' + MEDQ + '</dd>', '<dt>Phone lines</dt>\n            <dd>' + LINEAS + '</dd>')])
P('src/components/Footer.astro', [
    ('Office details based on Department of Human Services public dataset (current as of 9 January 2019). Always confirm by calling 13 24 68 (Centrelink) before visiting.',
     'Office details from Services Australia\'s published location data (checked November 2026); visitor and payment figures from Services Australia and DSS open data on data.gov.au. Check the official locator before visiting.'),
])
P('src/layouts/Base.astro', [
    ('  <Header />\n  <main>', '  <Header />\n  <div class="notice-bar" role="note"><div class="notice-inner"><i class="fas fa-circle-info"></i> Independent guide, not Services Australia or Centrelink. For official services go to <a href="https://www.servicesaustralia.gov.au" rel="noopener">servicesaustralia.gov.au</a>.</div></div>\n  <main>'),
])
print('sin aplicar:', falt)
