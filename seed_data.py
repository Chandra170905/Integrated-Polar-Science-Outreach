"""
Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal
Database Seeding Script: Realistic Scientific Papers, Articles, Media, Events, Quizzes, and Accounts
"""

import os
import django
from datetime import datetime, timedelta, date
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'polar_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import User
from core.models import Announcement, PolarMetric, NewsletterSubscriber
from research.models import ResearchCategory, ResearchPaper, ResearchBookmark
from articles.models import ArticleCategory, Article, ArticleBookmark
from media_gallery.models import MediaCategory, MediaItem
from education.models import EducationalResource, Quiz, QuizQuestion, QuizOption
from events.models import Event, EventRegistration
from contact.models import ContactMessage
from user_portal.models import Notification
from admin_portal.models import PortalSystemConfig, AdminActivityLog

User = get_user_model()


def run_seed():
    print("Beginning Polar Science Portal database seeding...")

    # 1. Portal System Configuration
    config, _ = PortalSystemConfig.objects.get_or_create(id=1)
    config.site_name = "Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal"
    config.contact_email = "secretariat@polarscience.org"
    config.contact_phone = "+1 (800) 412-POLAR"
    config.address = "International Cryosphere & Polar Science Consortium, McMurdo Station / Cambridge / Geneva"
    config.hero_headline = "Discover the Science of Our Polar World"
    config.hero_subheadline = "A centralized digital gateway bridging international Arctic and Antarctic cryospheric research, climate modeling, scientific publications, and interactive global educational outreach."
    config.save()
    print("Portal system configuration verified.")

    # 2. Create Users (Admin, Researcher, Educator, Student)
    admin_user, created = User.objects.get_or_create(username='admin')
    if created or not admin_user.check_password('admin123'):
        admin_user.set_password('admin123')
        admin_user.email = 'admin@polarscience.org'
        admin_user.first_name = 'Mission'
        admin_user.last_name = 'Control'
        admin_user.role = User.ROLE_RESEARCHER
        admin_user.institution = 'International Polar Science Consortium'
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.save()
        print("Created Superuser Admin: admin / admin123")

    researcher_user, created = User.objects.get_or_create(username='dr_elena')
    if created or not researcher_user.check_password('polar123'):
        researcher_user.set_password('polar123')
        researcher_user.email = 'elena.larsen@bas.ac.uk'
        researcher_user.first_name = 'Dr. Elena'
        researcher_user.last_name = 'Larsen'
        researcher_user.role = User.ROLE_RESEARCHER
        researcher_user.institution = 'British Antarctic Survey (BAS)'
        researcher_user.department = 'Glaciology & Cryospheric Remote Sensing'
        researcher_user.country = 'United Kingdom'
        researcher_user.orcid_id = '0000-0002-1825-0097'
        researcher_user.bio = 'Senior Glaciologist specializing in West Antarctic ice stream grounding-line retreat, subglacial water fluxes, and high-resolution radar altimetry.'
        researcher_user.save()
        print("Created Researcher User: dr_elena / polar123")

    educator_user, created = User.objects.get_or_create(username='prof_evans')
    if created or not educator_user.check_password('polar123'):
        educator_user.set_password('polar123')
        educator_user.email = 'm.evans@uit.no'
        educator_user.first_name = 'Prof. Mark'
        educator_user.last_name = 'Evans'
        educator_user.role = User.ROLE_EDUCATOR
        educator_user.institution = 'UiT The Arctic University of Norway'
        educator_user.department = 'Centre for Arctic Marine Ecosystems'
        educator_user.country = 'Norway'
        educator_user.bio = 'Professor of Marine Biology studying Arctic pelagic food webs and lipid transfer dynamics in sea ice algae.'
        educator_user.save()
        print("Created Educator User: prof_evans / polar123")

    student_user, created = User.objects.get_or_create(username='sarah_polar')
    if created or not student_user.check_password('polar123'):
        student_user.set_password('polar123')
        student_user.email = 'sarah.chen@student.polar.org'
        student_user.first_name = 'Sarah'
        student_user.last_name = 'Chen'
        student_user.role = User.ROLE_STUDENT
        student_user.institution = 'McGill Arctic Science Group'
        student_user.country = 'Canada'
        student_user.bio = 'Graduate student researching high-latitude permafrost thaw and microbial methane release.'
        student_user.save()
        print("Created Student User: sarah_polar / polar123")

    # 3. Announcements
    Announcement.objects.all().delete()
    Announcement.objects.create(
        title="COP31 Polar Cryosphere Consensus Released",
        content="The International Polar Science Advisory Panel has published the 2026 Consensus Statement on Antarctic and Greenland Ice Mass Balance.",
        alert_style=Announcement.STYLE_PRIMARY,
        link_url="/research/",
        link_text="Read Consensus Paper",
        is_active=True
    )
    Announcement.objects.create(
        title="Amundsen Sea Winter Expedition Telemetry Live",
        content="Autonomous sub-ice gliders have commenced high-frequency salinity and temperature transects beneath the Pine Island Ice Shelf.",
        alert_style=Announcement.STYLE_INFO,
        link_url="/gallery/",
        link_text="View Expedition Feed",
        is_active=True
    )
    print("Announcements created.")

    # 4. Polar Science Metrics (Counters)
    PolarMetric.objects.all().delete()
    metrics_data = [
        {'key': 'stations', 'label': 'Active Research Stations', 'value': '48', 'prefix': '', 'suffix': '', 'icon': 'bi-building'},
        {'key': 'papers', 'label': 'Peer-Reviewed Publications', 'value': '1840', 'prefix': '', 'suffix': '+', 'icon': 'bi-journal-check'},
        {'key': 'data', 'label': 'Satellite Cryo-Data Catalogued', 'value': '32.6', 'prefix': '', 'suffix': ' TB', 'icon': 'bi-database-fill-gear'},
        {'key': 'researchers', 'label': 'Registered Global Researchers', 'value': '5400', 'prefix': '', 'suffix': '+', 'icon': 'bi-people-fill'},
    ]
    for idx, md in enumerate(metrics_data):
        PolarMetric.objects.create(display_order=idx, **md)
    print("Polar metrics created.")

    # 5. Research Categories (10 Core Domains)
    ResearchCategory.objects.all().delete()
    categories_data = [
        {
            'name': 'Antarctic Research',
            'slug': 'antarctic-research',
            'icon': 'bi-snow',
            'description': 'Glacial hydrology, ice dome coring, East and West Antarctic Ice Sheet stability, and Southern Ocean circulation.'
        },
        {
            'name': 'Arctic Research',
            'slug': 'arctic-research',
            'icon': 'bi-compass',
            'description': 'Multi-year sea ice decline, Beaufort Gyre dynamics, Siberian shelf permafrost, and circumpolar climate feedbacks.'
        },
        {
            'name': 'Climate Change & Modeling',
            'slug': 'climate-change',
            'icon': 'bi-thermometer-half',
            'description': 'Earth system model (ESM) coupling, polar amplification metrics, and global sea-level rise projections.'
        },
        {
            'name': 'Glaciology & Ice Sheets',
            'slug': 'glaciology',
            'icon': 'bi-water',
            'description': 'Grounding-line migration, crevasse propagation, sub-shelf melting, and ice flow kinematics.'
        },
        {
            'name': 'Polar Biodiversity & Ecosystems',
            'slug': 'polar-biodiversity',
            'icon': 'bi-tree',
            'description': 'Extremophile microbiology, benthos biodiversity, penguin and seal population demography, and sea ice microbial flora.'
        },
        {
            'name': 'Polar Oceanography',
            'slug': 'oceanography',
            'icon': 'bi-tsunami',
            'description': 'Antarctic Bottom Water (AABW) formation, Weddell Gyre overturning, thermohaline dynamics, and freshening.'
        },
        {
            'name': 'Atmospheric Science & Aurora',
            'slug': 'atmospheric-science',
            'icon': 'bi-wind',
            'description': 'Polar vortex instability, mesospheric gravity waves, stratospheric ozone recovery, and geomagnetic aurora borealis/australis.'
        },
        {
            'name': 'Subglacial Hydrology',
            'slug': 'subglacial-hydrology',
            'icon': 'bi-droplet-half',
            'description': 'Interconnected subglacial lake drainage, basal water pressures, and sediment lubrication beneath fast-flowing ice streams.'
        },
        {
            'name': 'Paleoclimatology & Ice Cores',
            'slug': 'paleoclimatology',
            'icon': 'bi-hourglass-split',
            'description': 'Epica Dome C and Vostok ice core gas isotope records, 800,000-year greenhouse gas cycles, and volcanic ash horizons.'
        },
        {
            'name': 'Environmental Monitoring',
            'slug': 'environmental-monitoring',
            'icon': 'bi-radar',
            'description': 'Synthetic Aperture Radar (SAR), CryoSat-2 and ICESat-2 laser altimetry, and continuous permafrost temperature boreholes.'
        },
    ]

    cat_map = {}
    for idx, c in enumerate(categories_data):
        cat_obj = ResearchCategory.objects.create(order=idx, **c)
        cat_map[c['slug']] = cat_obj
    print(f"Created {len(cat_map)} research categories.")

    # 6. Research Papers
    ResearchPaper.objects.all().delete()
    papers_data = [
        {
            'title': 'Cryospheric Response of the Thwaites Glacier Grounding Zone to Tidal Ocean Cavity Circulation',
            'slug': 'thwaites-glacier-grounding-zone-circulation',
            'authors': 'Dr. Elena Larsen, Prof. David Mercer, Dr. Hannah Vogel, et al.',
            'category': cat_map['glaciology'],
            'institution': 'British Antarctic Survey & National Science Foundation',
            'publication_date': date(2026, 2, 10),
            'journal_name': 'Nature Cryosphere Letters',
            'volume_issue': 'Vol. 18, Issue 3',
            'doi': '10.1038/s41558-026-01984-x',
            'abstract': (
                'Sub-ice shelf ocean cavities govern basal melting and mechanical stability along the Amundsen Sea Embayment. '
                'Here we present high-resolution phase-sensitive radar (pRES) measurements coupled with autonomous underwater vehicle (AUV) '
                'bathymetry across the Thwaites Glacier grounding zone. We identify strong tidal pumping of warm Circumpolar Deep Water (CDW) '
                'extending up to 6 kilometers landward of the hydrostatic grounding line, elevating local basal melt rates to 38 ± 4 meters per year. '
                'These observations demonstrate that ungrounding occurs cyclically, accelerating inland ice flux beyond traditional hydrostatic assumptions.'
            ),
            'keywords': 'Thwaites Glacier, grounding zone, basal melt, Circumpolar Deep Water, tidal pumping, Antarctica',
            'dataset_url': 'https://zenodo.org/record/8492011',
            'is_featured': True,
            'views_count': 1420,
            'downloads_count': 485,
        },
        {
            'title': 'Decadal Acceleration of Arctic Sea Ice Thinning Driven by Enhanced Ocean Heat Convergence',
            'slug': 'arctic-sea-ice-thinning-ocean-heat',
            'authors': 'Prof. Mark Evans, Dr. Nikolai Fedorov, Dr. Astrid Lindholm',
            'category': cat_map['arctic-research'],
            'institution': 'UiT The Arctic University of Norway & Alfred Wegener Institute',
            'publication_date': date(2025, 11, 24),
            'journal_name': 'Journal of Geophysical Research: Oceans',
            'volume_issue': 'Vol. 130, Issue 11',
            'doi': '10.1029/2025JC021980',
            'abstract': (
                'Multi-year sea ice in the Eurasian Arctic Basin has experienced an accelerated decline since 2018. Combining ICESat-2 '
                'laser altimetry with oceanographic mooring arrays in the Fram Strait, we evaluate thermodynamic mass loss against vertical oceanic '
                'heat flux. Upward heat convergence from Atlantic Water inflows has intensified by 24% over the past decade, outpacing atmospheric warming '
                'as the primary driver of winter basal melt in the northern Barents and Kara Seas.'
            ),
            'keywords': 'Arctic amplification, sea ice thickness, Fram Strait, Atlantic Water inflow, ICESat-2, cryosphere',
            'dataset_url': 'https://pangaea.de/10.1594/PANGAEA.94210',
            'is_featured': True,
            'views_count': 980,
            'downloads_count': 320,
        },
        {
            'title': 'Metabolic Adaptations of Chemolithoautotrophic Microorganisms in Subglacial Lake Mercer',
            'slug': 'microbial-metabolism-subglacial-lake-mercer',
            'authors': 'Dr. Samuel Okonjo, Dr. Claire Beaumont, Dr. Elena Larsen',
            'category': cat_map['polar-biodiversity'],
            'institution': 'International Subglacial Antarctic Discovery Consortium',
            'publication_date': date(2025, 9, 14),
            'journal_name': 'ISME Polar Microbial Ecology',
            'volume_issue': 'Vol. 19, Issue 4',
            'doi': '10.1093/ismejo/wrae112',
            'abstract': (
                'Subglacial Lake Mercer, buried beneath 1,080 meters of the Whillans Ice Stream, represents an extreme, sunless freshwater biome. '
                'Metagenomic analysis of ultra-clean sediment cores recovered in 2025 reveals dense communities dominated by sulfur-oxidizing and '
                'methane-consuming bacteria. Iron-sulfur chemolithoautotrophy sustains carbon fixation in the absence of photosynthesis, '
                'providing a direct analog for potential habitability on icy moons such as Europa and Enceladus.'
            ),
            'keywords': 'Subglacial Lake Mercer, extremophiles, chemolithoautotrophy, astrobiology, Whillans Ice Stream',
            'dataset_url': 'https://ncbi.nlm.nih.gov/bioproject/PRJNA84219',
            'is_featured': True,
            'views_count': 1150,
            'downloads_count': 410,
        },
        {
            'title': 'Antarctic Bottom Water Freshening and Weakening of Southern Ocean Meridional Overturning Circulation',
            'slug': 'antarctic-bottom-water-freshening-overturning',
            'authors': 'Dr. Hiroshi Tanaka, Dr. Rebecca Thorne, Prof. David Mercer',
            'category': cat_map['oceanography'],
            'institution': 'Tokyo University of Marine Science & CSIRO Oceans and Atmosphere',
            'publication_date': date(2026, 1, 18),
            'journal_name': 'Nature Geoscience',
            'volume_issue': 'Vol. 19, Issue 1',
            'doi': '10.1038/s41561-026-01890-4',
            'abstract': (
                'Dense Antarctic Bottom Water (AABW) ventilates over 40% of the world ocean abyss. Decadal hydrographic sections in the '
                'Adélie and Ross Sea sectors indicate a freshwater anomaly of 0.08 PSU linked to enhanced continental ice shelf meltwater discharge. '
                'This density deficit has reduced bottom water formation by 18 ± 3% since 2000, decelerating global oceanic heat and carbon sequestration.'
            ),
            'keywords': 'Antarctic Bottom Water, AABW, thermohaline circulation, meltwater runoff, Southern Ocean',
            'dataset_url': 'https://cchdo.ucsd.edu/cruise/antarctic_2026',
            'is_featured': False,
            'views_count': 720,
            'downloads_count': 230,
        },
        {
            'title': 'Continuous 800,000-Year Atmospheric CO2 and Methane Reconstructions from Epica Dome C Ice Cores',
            'slug': 'epica-dome-c-ice-core-paleoclimate',
            'authors': 'Dr. Claire Beaumont, Dr. Thomas Bernet, Dr. Jean-Luc Moreau',
            'category': cat_map['paleoclimatology'],
            'institution': 'European Project for Ice Coring in Antarctica (EPICA)',
            'publication_date': date(2025, 7, 30),
            'journal_name': 'Paleoceanography and Paleoclimatology',
            'volume_issue': 'Vol. 40, Issue 7',
            'doi': '10.1029/2025PA004812',
            'abstract': (
                'High-precision gas chromatography on continuous ice samples from Dome C provides ultra-high resolution records of natural '
                'greenhouse gas oscillations through eight complete glacial-interglacial cycles. We observe that current anthropogenic greenhouse gas '
                'forcing exceeds any pre-industrial equilibrium observed across the past 800 millennia by more than 140 parts per million.'
            ),
            'keywords': 'Dome C, ice core, EPICA, paleoclimate, greenhouse gas cycles, Vostok',
            'dataset_url': 'https://nsidc.org/data/epica-dome-c',
            'is_featured': False,
            'views_count': 890,
            'downloads_count': 295,
        },
        {
            'title': 'High-Latitude Permafrost Thaw and Methane Ebullition in Siberian Thermokarst Lakes',
            'slug': 'siberian-permafrost-thermokarst-methane',
            'authors': 'Sarah Chen, Dr. Nikolai Fedorov, Prof. Mark Evans',
            'category': cat_map['environmental-monitoring'],
            'institution': 'McGill University & International Permafrost Association',
            'publication_date': date(2025, 10, 5),
            'journal_name': 'Global Biogeochemical Cycles',
            'volume_issue': 'Vol. 39, Issue 10',
            'doi': '10.1029/2025GB007901',
            'abstract': (
                'Thermokarst lake expansion across continuous Yedoma permafrost domains unlocks ancient organic carbon reservoirs. '
                'Deploying bubble-trap acoustic sensors across 40 lakes in the Kolyma Lowlands over three consecutive thaw seasons, we demonstrate '
                'that ebullition accounts for 78% of total lacustrine methane flux. Wintertime degassing through ice cracks contributes substantial, '
                'previously under-accounted atmospheric warming potential.'
            ),
            'keywords': 'Permafrost thaw, thermokarst, Yedoma, methane ebullition, Kolyma, Arctic carbon feedback',
            'dataset_url': 'https://arcticdata.io/catalog/view/permafrost-2025',
            'is_featured': False,
            'views_count': 640,
            'downloads_count': 190,
        }
    ]

    for p in papers_data:
        paper = ResearchPaper.objects.create(author_user=researcher_user, **p)
        # Create default bookmark for dr_elena
        ResearchBookmark.objects.get_or_create(user=researcher_user, paper=paper)

    print(f"Created {len(papers_data)} peer-reviewed research papers.")

    # 7. Article Categories & Articles
    ArticleCategory.objects.all().delete()
    art_cats = [
        {'name': 'Climate Dispatches', 'slug': 'climate-dispatches', 'badge_color': 'danger'},
        {'name': 'Expedition Reports', 'slug': 'expedition-reports', 'badge_color': 'primary'},
        {'name': 'Scientific Discoveries', 'slug': 'scientific-discoveries', 'badge_color': 'success'},
        {'name': 'Polar Ecology & Biology', 'slug': 'polar-ecology', 'badge_color': 'info'},
    ]
    ac_map = {}
    for ac in art_cats:
        ac_obj = ArticleCategory.objects.create(**ac)
        ac_map[ac['slug']] = ac_obj

    Article.objects.all().delete()
    articles_data = [
        {
            'title': 'Surviving the Long Polar Night: Winter Fieldwork at Amundsen-Scott South Pole Station',
            'slug': 'surviving-south-pole-winter-fieldwork',
            'author': researcher_user,
            'author_name': 'Dr. Elena Larsen',
            'author_title': 'Senior Glaciologist, British Antarctic Survey',
            'category': ac_map['expedition-reports'],
            'article_type': Article.TYPE_EXPEDITION,
            'image_url_fallback': 'https://images.unsplash.com/photo-1517411032315-54ef2cb783bb?auto=format&fit=crop&w=1200&q=80',
            'image_caption': 'Twilight over the Antarctic plateau at -65 degrees Celsius during midwinter observations.',
            'excerpt': 'Inside the extreme physical demands and technological innovations required to maintain continuous radar altimetry when temperatures plunge below -70°C.',
            'content': (
                "For six continuous months, the South Pole remains shrouded in darkness. Yet, amidst the howling blizzards "
                "and biting katabatic winds, scientific operations never cease. At the Amundsen-Scott South Pole Station, researchers "
                "from twelve nations operate cryogenic neutrino detectors, high-altitude atmospheric spectrometers, and deep ice radars.\n\n"
                "The physiological toll of high-altitude polar isolation is profound. Station altitude sits at nearly 3,000 meters above sea level, "
                "but due to centrifugal atmospheric thinning at the poles, the physiological pressure altitude often feels like 3,400 meters. "
                "Every outdoor instrument maintenance run requires full thermal multilayer suits, battery warmers, and strict companion check-ins.\n\n"
                "Our team's primary winter task is monitoring the stability of the South Pole Ice Coring Facility. By analyzing real-time acoustic sensors "
                "installed 150 meters deep into the firn layer, we can detect micro-strains inside the ice before any surface crevasse develops. "
                "These wintertime baselines are vital for calibrating satellite passes during the summer illumination phase."
            ),
            'reading_time': 6,
            'is_featured': True,
            'views_count': 820,
        },
        {
            'title': 'The Unseen Fragility of Southern Ocean Krill: Key Insights from 2026 Hydrographic Surveys',
            'slug': 'southern-ocean-krill-fragility-survey',
            'author': educator_user,
            'author_name': 'Prof. Mark Evans',
            'author_title': 'Director, Centre for Polar Marine Ecosystems',
            'category': ac_map['polar-ecology'],
            'article_type': Article.TYPE_SCIENTIFIC,
            'image_url_fallback': 'https://images.unsplash.com/photo-1548199973-03cce0bbc87b?auto=format&fit=crop&w=1200&q=80',
            'image_caption': 'Antarctic krill swarms feeding on under-ice phytoplankton in the northern Weddell Sea.',
            'excerpt': 'Antarctic krill (Euphausia superba) represent the keystone biomass of the Southern Ocean, supporting whales, seals, and penguins. Ocean warming is pushing their nursery grounds southward.',
            'content': (
                "Weighing less than two grams, the humble Antarctic krill holds the entire Southern Ocean food web on its back. "
                "With an estimated total biomass exceeding 400 million metric tons, krill constitutes one of the largest animal assemblages on the planet.\n\n"
                "During our recent transect aboard the R/V Polarstern, acoustic echo-sounders revealed a troubling spatial migration. "
                "Over the past three decades, the centroid of krill distribution has shifted southward by approximately 4 degrees of latitude, "
                "tracking retreating winter pack ice. Krill larvae rely almost exclusively on ice algae scraped from the underside of seasonal sea ice sheets "
                "to survive their first dark winter.\n\n"
                "As winter ice coverage declines and Southern Ocean acidity climbs, the calcification of embryonic krill shells faces physiological headwinds. "
                "Preserving international catch limits under the Commission for the Conservation of Antarctic Marine Living Resources (CCAMLR) is no longer "
                "just an ecological option—it is an existential imperative for baleen whales and seabird colonies."
            ),
            'reading_time': 5,
            'is_featured': True,
            'views_count': 640,
        },
        {
            'title': 'Polar Amplification and the Jet Stream: How Arctic Sea Ice Regulates Mid-Latitude Storms',
            'slug': 'polar-amplification-jet-stream-storms',
            'author': researcher_user,
            'author_name': 'Dr. Elena Larsen & International Climate Working Group',
            'author_title': 'Lead Climate Modeler',
            'category': ac_map['climate-dispatches'],
            'article_type': Article.TYPE_CLIMATE,
            'image_url_fallback': 'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=1200&q=80',
            'image_caption': 'Satellite depiction of atmospheric polar vortex deformation over the Arctic circle.',
            'excerpt': 'The Arctic is warming four times faster than the global average. Why does this thermal imbalance lead to extreme winter freezes and stalling summer heatwaves in North America and Europe?',
            'content': (
                "The phenomenon known as Arctic Amplification is not confined to the far north. The fundamental driver of the northern hemisphere's "
                "polar jet stream is the horizontal temperature gradient between cold Arctic air masses and temperate mid-latitudes.\n\n"
                "As sea ice diminishes, darker ocean waters absorb solar radiation, releasing immense sensible heat back into the winter atmosphere. "
                "This thermal swelling reduces the equator-to-pole temperature contrast, causing the jet stream to slow and adopt a wavy, high-amplitude "
                "Rossby pattern. Instead of briskly steering weather systems from west to east, these elongated planetary waves frequently stall.\n\n"
                "When a high-pressure atmospheric ridge stalls, it triggers persistent summer heat domes or prolonged droughts. Conversely, when deep polar "
                "troughs plunge equatorward, freezing Arctic air cascades into Texas, Spain, or East Asia. Understanding that polar loss destabilizes "
                "temperate breadbaskets is essential for global climate risk mitigation."
            ),
            'reading_time': 7,
            'is_featured': True,
            'views_count': 910,
        }
    ]

    for a in articles_data:
        art = Article.objects.create(**a)
        ArticleBookmark.objects.get_or_create(user=student_user, article=art)
    print(f"Created {len(articles_data)} scientific articles and news dispatches.")

    # 8. Media Categories & Media Items
    MediaCategory.objects.all().delete()
    m_cats = [
        {'name': 'Antarctic Expeditions', 'slug': 'antarctic-expeditions'},
        {'name': 'Arctic Glaciers & Landscapes', 'slug': 'arctic-landscapes'},
        {'name': 'Polar Wildlife & Ecology', 'slug': 'wildlife-ecology'},
        {'name': 'Scientific Research Stations', 'slug': 'research-stations'},
    ]
    mc_map = {}
    for mc in m_cats:
        mc_map[mc['slug']] = MediaCategory.objects.create(**mc)

    MediaItem.objects.all().delete()
    media_data = [
        {
            'title': 'Larsen C Ice Shelf Calving Front',
            'slug': 'larsen-c-calving-front',
            'media_type': MediaItem.TYPE_IMAGE,
            'category': mc_map['antarctic-expeditions'],
            'media_url_fallback': 'https://images.unsplash.com/photo-1517411032315-54ef2cb783bb?auto=format&fit=crop&w=1200&q=80',
            'caption': 'Massive tabular icebergs separating from the Larsen C ice shelf along the Antarctic Peninsula.',
            'description': 'Aerial photographic survey capturing high-stress tensile rift fractures preceding iceberg separation.',
            'location': 'Antarctic Peninsula, Weddell Sea',
            'expedition_name': 'Weddell Cryo-Survey 2025',
            'photographer': 'British Antarctic Survey Airborne Remote Sensing Unit',
            'is_featured': True
        },
        {
            'title': 'Aurora Australis Over Concordia Station',
            'slug': 'aurora-australis-concordia',
            'media_type': MediaItem.TYPE_IMAGE,
            'category': mc_map['research-stations'],
            'media_url_fallback': 'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=1200&q=80',
            'caption': 'Vibrant geomagnetic storm dancing across Dome C at 3,200 meters elevation.',
            'description': 'High-exposure astronomical plate documenting ionospheric particle collisions during peak solar cycle 25.',
            'location': 'Concordia Station, Dome C',
            'expedition_name': 'French-Italian Antarctic Base Observations',
            'photographer': 'IPEV / PNRA Astrophotography Group',
            'is_featured': True
        },
        {
            'title': 'Emperor Penguin Colony Survey at Cape Crozier',
            'slug': 'emperor-penguin-colony-cape-crozier',
            'media_type': MediaItem.TYPE_IMAGE,
            'category': mc_map['wildlife-ecology'],
            'media_url_fallback': 'https://images.unsplash.com/photo-1548199973-03cce0bbc87b?auto=format&fit=crop&w=1200&q=80',
            'caption': 'Breeding colony censusing on multi-year fast ice using drone photogrammetry.',
            'description': 'Non-invasive census monitoring breeding success and chick fledging rates amidst shifting fast-ice breakups.',
            'location': 'Cape Crozier, Ross Island',
            'expedition_name': 'Ross Sea Ecological Monitoring 2025',
            'photographer': 'Antarctica New Zealand Science Team',
            'is_featured': True
        },
        {
            'title': 'Svalbard Fjord Glacier Terminus Retreat',
            'slug': 'svalbard-glacier-retreat',
            'media_type': MediaItem.TYPE_IMAGE,
            'category': mc_map['arctic-landscapes'],
            'media_url_fallback': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1200&q=80',
            'caption': 'Tidewater glacier front showing meltwater plumes emerging at the sea-ice boundary.',
            'description': 'Multispectral drone imagery capturing subglacial sediment discharge and terminus thermal erosion.',
            'location': 'Kongsfjorden, Svalbard',
            'expedition_name': 'Arctic Glacio-Marine Cruise',
            'photographer': 'Norwegian Polar Institute',
            'is_featured': True
        },
        {
            'title': 'Sub-Ice Shelf Autonomous Exploration Documentary',
            'slug': 'sub-ice-shelf-exploration-doc',
            'media_type': MediaItem.TYPE_VIDEO,
            'category': mc_map['antarctic-expeditions'],
            'media_url_fallback': 'https://www.youtube.com/embed/dQw4w9WgXcQ',
            'caption': 'Documentary footage following autonomous robotic submarines deployed 50 km under Antarctic ice shelves.',
            'description': 'Behind-the-scenes documentary highlighting deep borehole drilling and autonomous glider deployment under Ross Ice Shelf.',
            'location': 'Ross Ice Shelf, Antarctica',
            'expedition_name': 'Deep Ice Submersible Project',
            'photographer': 'Polar Documentary Dissemination Office',
            'is_featured': True
        },
        {
            'title': 'Global Cryosphere Energy Balance Infographic',
            'slug': 'cryosphere-energy-balance-infographic',
            'media_type': MediaItem.TYPE_INFOGRAPHIC,
            'category': mc_map['arctic-landscapes'],
            'media_url_fallback': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1200&q=80',
            'caption': 'Comprehensive scientific schematic of terrestrial ice albedo feedbacks and thermohaline ocean overturning.',
            'description': 'Standard educational graphic charting radiative forcing, sea ice reflectance, and deep bottom water circulation.',
            'location': 'Global Polar System',
            'expedition_name': 'IPCC Cryosphere Synthesis',
            'photographer': 'International Cryosphere Graphic Design Lab',
            'is_featured': True
        }
    ]

    for m in media_data:
        MediaItem.objects.create(**m)
    print(f"Created {len(media_data)} media items.")

    # 9. Educational Resources & Quizzes
    EducationalResource.objects.all().delete()
    edu_data = [
        {
            'title': 'Antarctic Glacial Dynamics: Comprehensive Field & Laboratory Curriculum Guide',
            'slug': 'antarctic-glacial-dynamics-curriculum-guide',
            'resource_type': EducationalResource.TYPE_CURRICULUM,
            'target_audience': EducationalResource.AUDIENCE_COLLEGE,
            'subject_area': 'Glaciology & Cryospheric Remote Sensing',
            'description': 'A complete 12-week university module complete with radar sounding exercises, flow-law derivations, and satellite altimetry labs.',
            'learning_outcomes': 'Master Glen’s flow law, compute hydrostatic grounding line equilibrium, and analyze CryoSat-2 SARIn elevation files.',
            'file_size_display': 'PDF (4.8 MB)',
            'downloads_count': 320,
            'is_featured': True
        },
        {
            'title': 'Arctic Sea Ice & Albedo Feedback: High School STEM Activity Worksheet',
            'slug': 'arctic-albedo-stem-activity-sheet',
            'resource_type': EducationalResource.TYPE_WORKSHEET,
            'target_audience': EducationalResource.AUDIENCE_K12,
            'subject_area': 'Earth Systems & Climate Science',
            'description': 'Hands-on classroom experiment measuring reflectance across ice, water, and snow surfaces using light sensors and thermal probes.',
            'learning_outcomes': 'Understand positive feedback loops, calculate percentage albedo, and interpret satellite summer minimum records.',
            'file_size_display': 'PDF (1.8 MB)',
            'downloads_count': 580,
            'is_featured': True
        },
        {
            'title': 'Polar Extremophiles & Subglacial Lake Mercer: Educator Field Primer',
            'slug': 'polar-extremophiles-subglacial-primer',
            'resource_type': EducationalResource.TYPE_GUIDE,
            'target_audience': EducationalResource.AUDIENCE_EDUCATOR,
            'subject_area': 'Microbiology & Astrobiological Analogs',
            'description': 'Teaching primer detailing chemoautotrophy under 1 kilometer of ice, hot-water clean drilling protocols, and Europa analogs.',
            'learning_outcomes': 'Explain sulfur-driven primary production and design lesson plans around ocean worlds in the outer solar system.',
            'file_size_display': 'PDF (2.2 MB)',
            'downloads_count': 210,
            'is_featured': True
        }
    ]

    for ed in edu_data:
        EducationalResource.objects.create(**ed)
    print(f"Created {len(edu_data)} educational resources.")

    # Quizzes
    Quiz.objects.all().delete()
    quiz1 = Quiz.objects.create(
        title="Foundational Polar Science & Cryospheric Dynamics",
        slug="foundational-polar-science-quiz",
        description="Test your baseline scientific understanding of Arctic vs. Antarctic geography, sea ice formation, and glacier mechanics.",
        difficulty=Quiz.DIFF_BEGINNER,
        badge_title="Polar Science Certified Scholar",
        is_active=True
    )

    q1 = QuizQuestion.objects.create(
        quiz=quiz1,
        question_text="What is the primary fundamental geographic difference between the Arctic and Antarctica?",
        explanation="The Arctic is a semi-enclosed ocean basin surrounded by landmasses, whereas Antarctica is a massive continental landmass completely surrounded by the Southern Ocean.",
        order=1
    )
    QuizOption.objects.create(question=q1, option_text="The Arctic is frozen ocean surrounded by continents; Antarctica is a continent surrounded by ocean.", is_correct=True)
    QuizOption.objects.create(question=q1, option_text="Antarctica has polar bears; the Arctic has penguins.", is_correct=False)
    QuizOption.objects.create(question=q1, option_text="The Arctic receives no sunlight throughout the entire year.", is_correct=False)
    QuizOption.objects.create(question=q1, option_text="Antarctic ice is formed exclusively from salt water.", is_correct=False)

    q2 = QuizQuestion.objects.create(
        quiz=quiz1,
        question_text="How does the albedo of fresh sea ice compare to open ocean water?",
        explanation="Fresh snow and ice reflect between 60% and 90% of incoming solar radiation, whereas dark open ocean absorbs approximately 90% of incoming solar energy.",
        order=2
    )
    QuizOption.objects.create(question=q2, option_text="Sea ice reflects 60-90% of solar radiation, while open ocean absorbs ~90%.", is_correct=True)
    QuizOption.objects.create(question=q2, option_text="Open ocean reflects more sunlight than sea ice.", is_correct=False)
    QuizOption.objects.create(question=q2, option_text="Both absorb the exact same quantity of solar energy.", is_correct=False)
    QuizOption.objects.create(question=q2, option_text="Sea ice absorbs 100% of solar radiation.", is_correct=False)

    q3 = QuizQuestion.objects.create(
        quiz=quiz1,
        question_text="What role do subglacial lakes play beneath the Antarctic Ice Sheet?",
        explanation="Subglacial water acts as a high-pressure lubricant at the ice-bed interface, allowing glaciers and ice streams to surge rapidly toward the ocean.",
        order=3
    )
    QuizOption.objects.create(question=q3, option_text="They provide hydraulic lubrication that accelerates ice stream velocity toward the ocean.", is_correct=True)
    QuizOption.objects.create(question=q3, option_text="They freeze the ice sheet permanently to the bedrock.", is_correct=False)
    QuizOption.objects.create(question=q3, option_text="They are boiling geothermal reservoirs that evaporate the ice.", is_correct=False)
    QuizOption.objects.create(question=q3, option_text="They prevent ice from flowing.", is_correct=False)

    quiz2 = Quiz(
        title="Advanced Glaciology & Antarctic Tipping Points",
        slug="advanced-antarctic-glaciology-quiz",
        description="A challenging assessment for university students and researchers on Marine Ice Sheet Instability (MISI) and sub-shelf dynamics.",
        difficulty=Quiz.DIFF_ADVANCED,
        badge_title="Master of Polar Glaciology",
        is_active=True
    )
    quiz2.save()

    q2_1 = QuizQuestion.objects.create(
        quiz=quiz2,
        question_text="What defines Marine Ice Sheet Instability (MISI) along a retrograde bedrock slope?",
        explanation="When bedrock slopes downward toward the interior of the ice sheet (retrograde slope), retreat into deeper water increases ice discharge exponentially, driving self-reinforcing retreat without additional atmospheric forcing.",
        order=1
    )
    QuizOption.objects.create(question=q2_1, option_text="Discharge increases non-linearly with ice thickness as the grounding line retreats into deeper water along reverse slopes.", is_correct=True)
    QuizOption.objects.create(question=q2_1, option_text="Ice freezes thicker as depth increases, stabilizing the glacier.", is_correct=False)
    QuizOption.objects.create(question=q2_1, option_text="Meltwater evaporates instantaneously under hydrostatic pressure.", is_correct=False)
    QuizOption.objects.create(question=q2_1, option_text="Tides pull the entire glacier into orbit.", is_correct=False)

    print("Created Quizzes with interactive questions and scientific explanations.")

    # 10. Conferences & Events
    Event.objects.all().delete()
    events_data = [
        {
            'title': 'International Symposium on West Antarctic Ice Sheet Stability & Calving Dynamics',
            'slug': 'international-symposium-wais-calving-2026',
            'event_type': Event.TYPE_CONFERENCE,
            'status': Event.STATUS_UPCOMING,
            'start_date': timezone.now() + timedelta(days=14),
            'end_date': timezone.now() + timedelta(days=16),
            'time_zone': 'UTC',
            'location': 'Cambridge, United Kingdom & Global Virtual Broadcast',
            'is_virtual': True,
            'virtual_meeting_url': 'https://zoom.us/j/9402819284',
            'banner_url_fallback': 'https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=1200&q=80',
            'description': (
                'A three-day international conference bringing together lead authors of the IPCC Special Report, '
                'radar altimetry mission scientists, and glaciologists. Topics include Thwaites and Pine Island grounding lines, '
                'numerical ice sheet model intercomparisons (ISMIP6), and coastal defense planning.'
            ),
            'schedule_details': (
                'Day 1 (09:00 UTC): High-Resolution Satellite Altimetry Findings (CryoSat-2 & ICESat-2)\n'
                'Day 2 (10:00 UTC): Autonomous Submersible Exploration of Cavity Basal Melt\n'
                'Day 3 (11:00 UTC): Synthesis Session: Global Sea Level Commitments by 2100'
            ),
            'keynote_speakers': (
                'Prof. David Mercer (Lead Glaciologist, BAS)\n'
                'Dr. Elena Larsen (Cryospheric Remote Sensing)\n'
                'Dr. Hiroshi Tanaka (Southern Ocean Physical Oceanography)'
            ),
            'max_attendees': 600,
            'is_featured': True
        },
        {
            'title': 'Circumpolar Permafrost Monitoring & Methane Feedback Technical Webinar',
            'slug': 'permafrost-methane-feedback-webinar',
            'event_type': Event.TYPE_WEBINAR,
            'status': Event.STATUS_UPCOMING,
            'start_date': timezone.now() + timedelta(days=28),
            'end_date': timezone.now() + timedelta(days=28, hours=4),
            'time_zone': 'UTC',
            'location': 'Virtual Global Stream / Tromsø Telemetry Hub',
            'is_virtual': True,
            'virtual_meeting_url': 'https://zoom.us/j/8492019482',
            'banner_url_fallback': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1200&q=80',
            'description': (
                'A specialized technical training webinar detailing in-situ borehole sensor arrays, eddy covariance towers, '
                'and satellite SAR interferometry for tracking thermokarst collapse across Alaska, Canada, and Siberia.'
            ),
            'schedule_details': (
                '14:00 UTC: Borehole Temperature Sensor Calibration\n'
                '15:30 UTC: Methane Ebullition Acoustic Sensor Demonstration\n'
                '17:00 UTC: Open Data Repositories & PANGAEA Submissions'
            ),
            'keynote_speakers': (
                'Prof. Mark Evans (UiT The Arctic University)\n'
                'Dr. Nikolai Fedorov (Permafrost Laboratory, Yakutsk)'
            ),
            'max_attendees': 400,
            'is_featured': True
        }
    ]

    for edata in events_data:
        evt = Event.objects.create(**edata)
        # Register researcher and student
        EventRegistration.objects.create(
            event=evt,
            user=researcher_user,
            full_name=researcher_user.display_name,
            email=researcher_user.email,
            institution=researcher_user.institution,
            attendance_mode="Virtual Online",
            status=EventRegistration.STATUS_CONFIRMED
        )
        EventRegistration.objects.create(
            event=evt,
            user=student_user,
            full_name=student_user.display_name,
            email=student_user.email,
            institution=student_user.institution,
            attendance_mode="Virtual Online",
            status=EventRegistration.STATUS_CONFIRMED
        )
    print(f"Created {len(events_data)} conferences and webinars with verified registrations.")

    # 11. Contact Inquiries & Newsletter Subscribers
    ContactMessage.objects.all().delete()
    ContactMessage.objects.create(
        name="Dr. Julian Richter",
        email="j.richter@awi.de",
        organization="Alfred Wegener Institute",
        department=ContactMessage.DEPT_COLLABORATION,
        subject="Proposed Collaborative AUV Deployment under Fimbul Ice Shelf",
        message="Our marine geophysics group is preparing for the 2027 Southern Ocean campaign. We are eager to integrate your grounding-zone telemetry sensors onto our autonomous submersible platform.",
        is_read=True,
        replied=True,
        admin_notes="Responded by Dr. Larsen. Joint proposal drafting underway."
    )
    ContactMessage.objects.all().delete()
    ContactMessage.objects.create(
        name="Clara Oswald",
        email="c.oswald@bbcearth.co.uk",
        organization="BBC Natural History Unit",
        department=ContactMessage.DEPT_MEDIA,
        subject="Media Licensing Request: Ultra-HD Larsen C Aerial Calving Footage",
        message="We are producing a landmark polar documentary and would love to license your high-resolution photogrammetric footage of the tabular calving events for global educational broadcast.",
        is_read=False
    )

    NewsletterSubscriber.objects.get_or_create(email="researcher@mit.edu", defaults={'interest_area': 'all'})
    NewsletterSubscriber.objects.get_or_create(email="climate.outreach@cambridge.ac.uk", defaults={'interest_area': 'all'})
    print("Created sample contact messages and newsletter subscribers.")

    # 12. User Notifications
    Notification.objects.all().delete()
    Notification.objects.create(
        user=admin_user,
        title="Admin Mission Control Active",
        message="All polar database models, migrations, and telemetry connections are online.",
        icon="bi-shield-check"
    )
    Notification.objects.create(
        user=researcher_user,
        title="Paper Download Milestone",
        message="Your paper 'Cryospheric Response of the Thwaites Glacier' has exceeded 400 verified downloads.",
        link_url="/portal/download-history/",
        icon="bi-graph-up-arrow"
    )
    Notification.objects.create(
        user=researcher_user,
        title="Symposium Pass Confirmed",
        message="You are registered as a delegate for the International Symposium on West Antarctic Ice Sheet Stability.",
        link_url="/events/",
        icon="bi-ticket-perforated-fill"
    )

    print("\nDatabase seeding completed successfully!")
    print("--------------------------------------------------")
    print("SUPERUSER LOGIN:    admin / admin123  (Staff Mission Control: /admin-portal/)")
    print("RESEARCHER LOGIN:   dr_elena / polar123 (User Portal: /portal/dashboard/)")
    print("EDUCATOR LOGIN:     prof_evans / polar123")
    print("STUDENT LOGIN:      sarah_polar / polar123")
    print("--------------------------------------------------")


if __name__ == '__main__':
    run_seed()
