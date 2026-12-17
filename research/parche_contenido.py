"""Recuperacion dic 2026: saca datos inventados o sin fuente de guias y /services/ (data/centrelink.json).
Montos, umbrales, plazos y tiempos de espera sin fuente se reemplazan por datos oficiales (src/data/*.json) o se quitan.
Idempotente: cada reemplazo solo se aplica si encuentra el texto viejo. Uso: python3 research/parche_contenido.py
"""
import json
from pathlib import Path
ROOT = Path(__file__).parent.parent
J = ROOT / 'data/centrelink.json'
d = json.loads(J.read_text())
TEL = json.loads((ROOT / 'src/data/telefonia.json').read_text())
NAC = json.loads((ROOT / 'src/data/nacional.json').read_text())
P = NAC['programas']
t = TEL[-1]
fmt = lambda n: f'{n:,}'
item = {x['slug']: x for x in d['guides'] + d['services']}
faltan = []

def walk(o, f):
    if isinstance(o, str): return f(o)
    if isinstance(o, list): return [walk(x, f) for x in o]
    if isinstance(o, dict): return {k: walk(v, f) for k, v in o.items()}
    return o

def rep(slug, old, new):
    s = json.dumps(item[slug], ensure_ascii=False)
    if json.dumps(old, ensure_ascii=False)[1:-1] not in s:
        if json.dumps(new, ensure_ascii=False)[1:-1] not in s: faltan.append((slug, old[:60]))
        return
    item[slug].update(walk(item[slug], lambda x: x.replace(old, new)))

def sec(slug, heading, new_heading=None, body=None):
    secs = item[slug]['sections']
    for i, s in enumerate(secs):
        if s['heading'] in (heading, new_heading):
            if body is None: secs.pop(i)
            else: secs[i] = {'heading': new_heading or heading, 'body': body}
            return
    if body is not None and new_heading and not any(s['heading'] == new_heading for s in secs): faltan.append((slug, 'sec ' + heading))

def faq(slug, q, nq=None, a=None):
    fs = item[slug]['faqs']
    for i, f in enumerate(fs):
        if f['q'] in (q, nq):
            if a is None: fs.pop(i)
            else: fs[i] = {'q': nq or q, 'a': a}
            return

days = lambda k: P[k]['days']
LINEAS = ('<strong>132 850</strong> — Employment services (JobSeeker, Youth Allowance as a job seeker)',
          '<strong>136 150</strong> — Families (Family Tax Benefit, Parenting Payment)',
          '<strong>132 300</strong> — Older Australians (Age Pension)',
          '<strong>132 717</strong> — Disability, sickness and carers',
          '<strong>132 490</strong> — Youth and students',
          '<strong>132 011</strong> — Medicare')
FUENTE_LINEAS = 'Line numbers as published in Centrelink phone directories (checked 17 December 2026). Confirm on the official <a href="https://www.servicesaustralia.gov.au/phone-us">Phone us</a> page. <a href="/guides/centrelink-call-wait-times/#phone-lines">All lines and sources</a>.'

# ---------- how-to-book
g = 'how-to-book-centrelink-appointment'
rep(g, 'Booking a Centrelink appointment can be frustrating — phone lines have notorious wait times and walk-ins can mean hours of waiting.',
    f'Most Centrelink appointments are booked by phone or through a myGov message. In July–September 2026 callers to the main Centrelink payment lines waited {round(min(t[k]["asa_min"] for k in ("employment", "families", "older", "disability", "youth")))} to {round(max(t[k]["asa_min"] for k in ("employment", "families", "older", "disability", "youth")))} minutes on average before an officer answered, according to Services Australia\'s quarterly operational data.')
rep(g, ' Plus tips for getting through when wait times are bad.', '')
sec(g, 'Option 1 — Phone (most common)', 'Option 1 — Phone (most common)', ['Call the line for your payment type:', *LINEAS,
    'Tell the officer what you need. They will either resolve it by phone or book an in-person appointment for you.', FUENTE_LINEAS])
rep(g, 'A Centrelink officer will reply within 7 working days and may offer an appointment if needed.', 'A Centrelink officer replies in your myGov inbox and can offer an appointment if one is needed.')
sec(g, 'Option 3 — In person at a Service Centre', 'Option 3 — In person at a Service Centre', [
    'Walk into any <a href="/">Centrelink Service Centre</a>. Without a booking you join the queue on arrival.',
    'Each of our centre pages shows how many visitors that centre served per day in July–September 2026 and how many left before being seen, from Services Australia\'s operational data. A quieter centre nearby can be worth the trip.',
    'Bring all required documents — see <a href="/guides/what-to-bring-to-centrelink/">what to bring</a> — so you can resolve everything in one visit.'])
rep(g, 'When phone wait times are extreme, an automated voice option may offer to call you back instead of making you wait on hold.', 'On some lines the phone menu may offer to call you back instead of keeping you on hold.')
rep(g, 'Not always available, but a huge time-saver when offered.', 'It is not offered on every call.')
sec(g, 'Best times to call (for shortest wait)', 'Average phone wait by line', [
    f'Services Australia publishes the average time callers wait before an officer answers, per line and per quarter. It does not publish waits by day of the week or time of day.',
    f'In July–September 2026: Employment services {round(t["employment"]["asa_min"])} min, Families {round(t["families"]["asa_min"])} min, Older Australians {round(t["older"]["asa_min"])} min, Disability and carers {round(t["disability"]["asa_min"])} min, Youth and students {round(t["youth"]["asa_min"])} min.',
    'See the full quarter-by-quarter table on our <a href="/guides/centrelink-call-wait-times/">Centrelink call wait times</a> page.'])
faq(g, 'Why are Centrelink wait times so long?', 'How busy are the Centrelink phone lines?',
    f'In July–September 2026 the Centrelink payment lines handled {fmt(t["centrelink"]["handled"])} calls. {fmt(t["centrelink"]["answered"])} were answered by an officer, {fmt(t["centrelink"]["abandoned"])} callers hung up while waiting and {fmt(t["centrelink"]["congested"])} calls received a busy (congestion) message. Source: Services Australia Service Delivery operational data, Q1 2026-27.')

# ---------- what-to-bring
g = 'what-to-bring-to-centrelink'
sec(g, '1. Identity documents (always required)', '1. Identity documents (always required)', [
    'Services Australia needs to confirm your identity with original documents, especially the first time you deal with Centrelink.',
    'Documents people commonly use include an Australian birth certificate, Australian passport, citizenship certificate, driver licence, Medicare card and bank card.',
    'Which combination you need depends on your situation. Check the official proof of identity requirements on <a href="https://www.servicesaustralia.gov.au">servicesaustralia.gov.au</a> before you go.',
    'Bring originals, not photocopies.'])
rep(g, 'Find on your tax return or call ATO 13 28 61.', 'You can find it on your tax return or in your ATO online account through myGov.')
rep(g, 'Find it on previous Centrelink letters, your <a href=\\"https://my.gov.au\\">myGov</a> Centrelink page, or by calling 13 24 68.', 'Find it on previous Centrelink letters or your <a href=\\"https://my.gov.au\\">myGov</a> Centrelink page.')
rep(g, 'Find it on previous Centrelink letters, your <a href="https://my.gov.au">myGov</a> Centrelink page, or by calling 13 24 68.', 'Find it on previous Centrelink letters or your <a href="https://my.gov.au">myGov</a> Centrelink page.')
rep(g, '<strong>Auslan interpreter</strong>: Request through your Centrelink contact 1–2 weeks before.', '<strong>Auslan interpreter</strong>: ask for one when you book your appointment.')
rep(g, '<strong>Disability access</strong>: Most Service Centres have wheelchair access and hearing loops. Confirm before visit if specific needs.', '<strong>Disability access</strong>: tell Services Australia about access needs when you book.')
faq(g, "What if I don't have 100 points of ID?", "What if I don't have the usual identity documents?",
    'Services Australia has other ways to confirm identity in some situations. Call the line for your payment before you visit to explain what documents you have.')

# ---------- call-wait-times (la sección de datos oficiales se arma en la plantilla con telefonia.json)
g = 'centrelink-call-wait-times'
LO = round(min(t[k]["asa_min"] for k in ("employment", "families", "older", "disability", "youth")))
HI = round(max(t[k]["asa_min"] for k in ("employment", "families", "older", "disability", "youth")))
item[g]['title'] = f'Centrelink Call Wait Times by Line: {LO} to {HI} Minutes (2026 Data)'
item[g]['h1'] = 'Centrelink Call Wait Times by Phone Line'
item[g]['meta'] = f'Official average Centrelink call wait times by line, quarter by quarter. In Jul–Sep 2026 main lines averaged {LO}–{HI} min. Which line to call and how to skip the queue.'
item[g]['intro'] = (f'On the main Centrelink payment lines callers waited <strong>{LO} to {HI} minutes</strong> on average before an officer answered in July–September 2026, depending on the line '
    f'(the average across every Centrelink queue, including shorter specialist ones, was {round(t["centrelink"]["asa_min"])} minutes). '
    'These are the official averages Services Australia publishes every quarter. Below you will find them line by line, the numbers to call and the ways to avoid the queue.')
sec(g, 'Average wait times by day of week')
sec(g, 'Best times of day to call')
sec(g, 'Tactics to skip or shorten the queue', 'Ways to skip or shorten the queue', [
    '<strong>Use myGov messaging</strong> for non-urgent matters: send a message instead of calling.',
    '<strong>Accept a call-back</strong> if the phone menu offers one, instead of holding.',
    '<strong>Call the right line</strong> for your payment, so you are not transferred.',
    '<strong>Have everything ready</strong>: your Customer Reference Number (CRN), claim number and ID details.',
    '<strong>Do it online</strong>: many tasks do not need a call. See <a href="/guides/services-australia-online-vs-in-person/">online vs in person</a>.'])
sec(g, 'Specialist phone lines')
faq(g, 'Are wait times worse during certain times of year?', 'Are wait times worse at certain times of year?',
    'The official data is quarterly. Over the last five quarters the Centrelink payment lines averaged: ' + '; '.join(f'{q["q"]} {round(q["centrelink"]["asa_min"])} min' for q in TEL if 'centrelink' in q) + '. Source: Services Australia Service Delivery operational data.')
faq(g, 'Why does it take so long to get through?', 'How many calls does Centrelink get?',
    f'In July–September 2026 the Centrelink payment lines handled {fmt(t["centrelink"]["handled"])} calls; {fmt(t["centrelink"]["congested"])} callers heard a busy (congestion) message and {fmt(t["centrelink"]["abandoned"])} hung up while waiting. Source: Services Australia Service Delivery operational data, Q1 2026-27.')
faq(g, 'Is the call-back service always offered?', 'Is the call-back service always offered?', 'No. It depends on the line and on demand at the time of your call. Listen to the phone menu options.')

# ---------- online vs in person
g = 'services-australia-online-vs-in-person'
rep(g, 'non-urgent enquiries, replies in 7 working days.', 'non-urgent enquiries, answered in your myGov inbox.')
rep(g, ' Libraries also offer free myGov help sessions.', '')
rep(g, 'Verify your identity (you can do this with a Medicare card and bank details for many people).', 'Verify your identity with the options myGov offers.')

# ---------- services
def tramite(prog, label):
    p = P[prog]
    return (f'Processing time: in July–September 2026 Services Australia completed {fmt(p["completed"])} {label} claims with an average of <strong>{p["days"]} days</strong> to process, '
            f'and {round(p["pct_within"] * 100)}% were completed within its own standard (Services Australia Service Delivery operational data).')
g = 'centrelink-payments'
rep(g, 'You\'ll need a Customer Reference Number (CRN) — request one if you don\'t have one yet by calling <strong>13 24 68</strong> or visiting a Service Centre.', 'You\'ll need a Customer Reference Number (CRN). If you don\'t have one, you get it when you first claim or at a Service Centre.')
rep(g, 'The application process typically takes 21–28 days to assess.', f'Processing times differ by payment: in July–September 2026 the average was {days("JobSeeker Payment")} days for JobSeeker Payment, {days("Age Pension")} days for Age Pension and {days("Disability Support Pension")} days for Disability Support Pension (Services Australia operational data).')
rep(g, '(currently 67)', '(67)')
faq(g, 'How many people receive Centrelink payments?', 'How many people receive Centrelink payments?',
    f'In September 2026 the Department of Social Services counted {fmt(NAC["nacional"]["age"])} Age Pension recipients, {fmt(NAC["nacional"]["jobseeker"])} JobSeeker Payment recipients, {fmt(NAC["nacional"]["dsp"])} on Disability Support Pension and {fmt(NAC["nacional"]["ftba"])} receiving Family Tax Benefit Part A. Source: DSS Benefit and Payment Recipient Demographics, September 2026.')

g = 'medicare-services'
rep(g, '<strong>Mental health</strong> — under Mental Health Care Plans, Medicare covers up to 10 sessions/year with psychologists.', '<strong>Mental health</strong> — under a Mental Health Treatment Plan from your GP, Medicare covers a set number of sessions with psychologists each year.')
rep(g, "it's funded by the Medicare Levy (2% of taxable income) and government revenue.", "it's funded through the Medicare Levy and general government revenue.")
rep(g, '13 20 11 — general Medicare line. For from-overseas calls, use +61 3 9035 8001.', '132 011 is the Medicare line for individuals. From overseas, Services Australia lists +61 1300 300 271 for Medicare entitlement statements.')

g = 'jobseeker-payment'
rep(g, 'It replaced Newstart Allowance in 2020 and applies', 'It applies')
rep(g, 'You must meet the residence rule (generally 4 years of Australian residency, with some exceptions for newly arrived residents or refugees).', 'You must meet the residence rules. Newly arrived residents may have a waiting period, with exceptions such as refugees.')
rep(g, 'You must meet income and assets tests — these have thresholds and tapering rates.', 'You must meet the income and assets tests.')
sec(g, 'How much you receive', 'How much you receive', [
    'JobSeeker rates depend on whether you are single or partnered, have dependent children, or are 55 or older. Rates are updated on 20 March and 20 September each year.',
    'Check the current maximum rates on Services Australia\'s <a href="https://www.servicesaustralia.gov.au/how-much-jobseeker-payment-you-can-get">How much you can get</a> page before you plan around a figure.',
    'Your payment reduces if your income is above the income free area, and supplements such as Rent Assistance or the Energy Supplement may be added.'])
rep(g, '<strong>Job searches</strong> — most jobseekers need to apply for 4–20 jobs per month, depending on circumstances.', '<strong>Job searches</strong> — the number of job applications you must do each month is set in your Job Plan.')
rep(g, 'request one by calling 13 28 50 or visiting a Centrelink Service Centre.', 'you get one when you claim, or at a Centrelink Service Centre.')
rep(g, 'Wait for assessment (usually 14–28 days). You\'ll receive a written decision via myGov.', f'Wait for assessment. In July–September 2026 JobSeeker claims took {days("JobSeeker Payment")} days on average to process. You\'ll receive a written decision via myGov.')
faq(g, 'Can I work while on JobSeeker?', 'Can I work while on JobSeeker?', 'Yes, but earnings above the income free area reduce your payment, and you must report them every fortnight. Check the official income test for the current thresholds.')
faq(g, 'Is JobSeeker enough to live on?', 'How many people are on JobSeeker?', f'{fmt(NAC["nacional"]["jobseeker"])} people were receiving JobSeeker Payment in September 2026 (DSS Benefit and Payment Recipient Demographics). Our centre pages show how many live in each local council area.')

g = 'age-pension-application'
rep(g, 'Around 2.5 million Australians receive the full or part Age Pension.', f'{fmt(NAC["nacional"]["age"])} Australians were receiving the Age Pension in September 2026, according to the Department of Social Services.')
rep(g, 'As of 2026, the qualifying age is <strong>67</strong> (it gradually increased from 65 between 2017 and 2023).', 'The qualifying age is now <strong>67</strong>.')
rep(g, 'Generally you must be an Australian resident and have been so for at least 10 years total, with one continuous period of 5 years.', 'You must be an Australian resident and meet the minimum residence period set by Services Australia.')
rep(g, "<strong>Apply up to 13 weeks before your 67th birthday</strong>. Don't wait — applications take time to process.", '<strong>Apply before you reach Age Pension age</strong> — applications take time to process.')
rep(g, 'Your income (from employment, super, investments) must be below certain thresholds. Below approximately $204/fortnight for singles, you receive the full pension. Above that, the pension reduces 50 cents in the dollar.', 'Your income (from employment, super, investments) is assessed. Above the income threshold your pension reduces gradually.')
rep(g, 'Your assets (excluding your primary home) must be below thresholds. For singles, the limit for full pension is approximately $314,000; for couples it\'s $470,000.', 'Your assets (excluding your primary home) are assessed against thresholds that differ for singles, couples and homeowners.')
sec(g, 'How much the Age Pension pays', 'How much the Age Pension pays', [
    'The maximum rate depends on whether you are single or a couple, and includes the basic rate, Pension Supplement and Energy Supplement. Rates are updated on 20 March and 20 September each year.',
    'Check the current rates on Services Australia\'s <a href="https://www.servicesaustralia.gov.au/how-much-age-pension-you-can-get">How much you can get</a> page.',
    'Additional help may apply: Rent Assistance (if you rent) and the Pensioner Concession Card.'])
rep(g, '<strong>6.</strong> Wait for assessment (typically 4–8 weeks).', f'<strong>6.</strong> Wait for assessment. In July–September 2026 Age Pension claims took {days("Age Pension")} days on average to process.')
faq(g, 'Can I work and receive the Age Pension?', 'Can I work and receive the Age Pension?', 'Yes. The Work Bonus lets you earn some employment income before it affects your pension. Above that, the standard income test applies.')

g = 'disability-support-pension'
rep(g, 'It\'s one of the most stringent Centrelink payments to qualify for — most applications are initially refused.',
    f'It\'s one of the hardest Centrelink payments to qualify for: in July–September 2026 Services Australia granted {fmt(P["Disability Support Pension"]["granted"])} DSP claims and rejected {fmt(P["Disability Support Pension"]["rejected"])}.')
rep(g, 'It must result in an impairment rating of 20 points or more under the Impairment Tables.', 'It is rated under the Impairment Tables.')
rep(g, '<strong>6.</strong> Wait for the decision (typically 12–16 weeks for DSP — longer than most Centrelink payments).', f'<strong>6.</strong> Wait for the decision. In July–September 2026 DSP claims took {days("Disability Support Pension")} days on average to process, against {days("JobSeeker Payment")} days for JobSeeker.')
rep(g, '<strong>7.</strong> If denied, you have <strong>13 weeks</strong> to appeal — see internal review then Administrative Appeals Tribunal (AAT).', '<strong>7.</strong> If your claim is rejected, you can ask for an internal review and then an external review. Your decision letter explains the time limits.')
rep(g, ' or impairment rating below 20 points', ' or an impairment rating that is too low')

g = 'family-tax-benefit'
sec(g, 'Family Tax Benefit Part A', 'Family Tax Benefit Part A', ['<strong>Paid for each dependent child</strong> aged 0–15, or 16–19 in full-time secondary study.',
    'The rate depends on your family income and the age of each child, and reduces above an income threshold.',
    'Check current rates on Services Australia\'s <a href="https://www.servicesaustralia.gov.au/how-much-family-tax-benefit-part-you-can-get">How much you can get</a> page.',
    'Includes an end-of-year supplement if you\'ve lodged your tax return.'])
sec(g, 'Family Tax Benefit Part B', 'Family Tax Benefit Part B', ['Additional payment for <strong>single-parent families</strong> or <strong>families with one main income earner</strong>.',
    'The rate depends on the age of your youngest child and on the income of the primary and secondary earner.',
    f'{fmt(NAC["nacional"]["ftba"])} families received Part A in September 2026 (DSS).'])

g = 'parenting-payment'
rep(g, 'Paid until youngest child turns <strong>14</strong> (was extended from age 8 in 2023).', 'Paid until youngest child turns <strong>14</strong>.')
rep(g, 'Maximum rate (2026): approximately $1,000/fortnight (includes supplements).', 'Rates are updated on 20 March and 20 September each year; check the current figure on servicesaustralia.gov.au.')
rep(g, 'Income-tested: full payment if income below ~$219/fortnight; tapers above.', 'Income-tested: the payment reduces above the income free area.')
rep(g, 'Mutual obligations apply when youngest child turns 6 (typically 30 hours/week of work, study, or job search activity).', 'Mutual obligation requirements can apply once your youngest child turns 6.')
rep(g, 'Maximum rate (2026): approximately $738/fortnight.', 'Paid at a lower rate than Parenting Payment Single.')
rep(g, 'Application process typically takes 14–21 days.', f'In July–September 2026 Parenting Payment Single claims took {days("Parenting Payment Single")} days on average to process (Services Australia operational data).')

g = 'youth-allowance'
sec(g, 'Payment rates (2026)', 'Payment rates', ['The rate depends on your age, whether you live at home or away, and whether you have a partner or children.',
    'Rates are updated each year; check the current figures on Services Australia\'s Youth Allowance page.',
    'Additional supplements may apply, such as Rent Assistance and the Energy Supplement.'])
rep(g, 'Full rate if parents\' combined income below ~$58,000.', 'Your payment reduces once your parents\' combined income is above a threshold.')
rep(g, 'Reduces 20 cents per dollar above the threshold.', '')
rep(g, 'Cuts out entirely when parental income reaches approximately $160,000+ (varies by household size).', 'The cut-out point depends on family size.')

g = 'carer-payment'
rep(g, '<strong>Carer Allowance</strong> is a supplementary, fortnightly payment of ~$159 to help with the costs of caring.', '<strong>Carer Allowance</strong> is a supplementary fortnightly payment to help with the costs of caring.')
rep(g, 'If you do paid work, study, or volunteer activities, this can\'t exceed <strong>25 hours per week</strong> combined.', 'Paid work, study and volunteering are allowed only up to a weekly hours limit.')
rep(g, 'There\'s a family income test of approximately $250,000/year (very high — most people qualify).', 'There\'s a family income test with a high threshold.')
rep(g, 'Allow 6–8 weeks for processing.', f'In July–September 2026 Carer Payment claims took {days("Carer Payment")} days and Carer Allowance claims {days("Carer Allowance")} days on average to process (Services Australia operational data).')
rep(g, 'Income and assets must be below thresholds (same as Age Pension thresholds approximately).', 'Income and assets tests apply.')
faq(g, 'I work part-time — can I still get Carer Payment?', 'I work part-time — can I still get Carer Payment?', 'Possibly. Work, study and volunteering together must stay under the weekly hours limit set by Services Australia.')
faq(g, 'What about the Carer Supplement?', 'What about the Carer Supplement?', 'It is an annual lump sum paid each July to eligible Carer Payment and Carer Allowance recipients. You don\'t need to apply separately.')

g = 'medicare-card-replacement'
rep(g, 'call Medicare on 13 20 11.', 'call Medicare on 132 011.')
rep(g, 'Current mailing address — replacement cards are posted, taking 1–4 weeks', 'Current mailing address — replacement cards are posted')
faq(g, 'How long does the new card take to arrive?', 'How long does the new card take to arrive?', 'It is posted to your address on file. Use the digital card in the Express Plus Medicare app in the meantime.')
faq(g, 'What if I never received a card after enrolling?', 'What if I never received a card after enrolling?', 'Check that your address is correct in myGov, then call Medicare on 132 011 or visit a Service Centre to have the card reissued.')

for k in ('guides', 'services'):
    d[k] = [item[x['slug']] for x in d[k]]
# errata del dataset: "Paramatta" -> "Parramatta" (el slug no cambia)
d = walk(d, lambda x: x.replace('Paramatta Service Centre', 'Parramatta Service Centre'))
J.write_text(json.dumps(d, ensure_ascii=False, indent=2))
print('sin aplicar:', faltan)
