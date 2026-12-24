from datetime import date, time, timedelta

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from alumni.models import AlumniProfile
from core.models import ContentBlock, MerchandiseItem, PulseItem, SiteSetting
from devotions.models import Devotional
from events.models import Event
from gallery.models import GalleryItem
from leadership.models import Leader
from ministries.models import Ministry
from testimonies.models import Testimony


class Command(BaseCommand):
    help = "Load Campus Pulse development seed data."

    def handle(self, *args, **options):
        SiteSetting.objects.get_or_create(
            ministry_name="Campus Pulse",
            defaults={
                "institution": "Christian Union - Ndejje University",
                "slogan": "POTTER'S TIME",
                "scripture_reference": "1 Timothy 4:12",
                "semester_theme": "Kingdom Alignment",
                "footer_text": "Raising a generation for Kingdom impact.",
            },
        )

        for order, item in enumerate(
            [
                ("NEXT GATHERING", "Sunday Fellowship", "9:00 AM"),
                ("CURRENT THEME", "Kingdom Alignment", "Semester focus"),
                ("SCRIPTURE", "1 Timothy 4:12", "Scripture of the week"),
                ("UP NEXT", "Bonfire Night", "Registration opening soon"),
            ]
        ):
            PulseItem.objects.update_or_create(
                label=item[0],
                defaults={"title": item[1], "detail": item[2], "display_order": order, "is_active": True},
            )

        content_blocks = [
            ("Home", "home.hero.background", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Home", "home.hero.label", "Hero label", ContentBlock.SHORT_TEXT, "Christian Union - Ndejje University", 20),
            ("Home", "home.hero.tagline", "Hero tagline", ContentBlock.SHORT_TEXT, "A generation set apart to make a difference.", 30),
            (
                "Home",
                "home.hero.copy",
                "Hero supporting copy",
                ContentBlock.LONG_TEXT,
                "A Christ-centered family raising students to encounter God, discover purpose, grow spiritually, and impact their generation.",
                40,
            ),
            ("Home", "home.hero.primary_button", "Hero primary button", ContentBlock.SHORT_TEXT, "Join the Family", 50),
            ("Home", "home.hero.secondary_button", "Hero secondary button", ContentBlock.SHORT_TEXT, "Discover Campus Pulse", 60),
            ("Home", "home.about.image", "About section image URL", ContentBlock.URL, "", 70),
            ("Home", "home.about.eyebrow", "About section eyebrow", ContentBlock.SHORT_TEXT, "Welcome Home", 80),
            ("Home", "home.about.title", "About section title", ContentBlock.SHORT_TEXT, "More than a ministry. We are family.", 90),
            (
                "Home",
                "home.about.lead",
                "About section lead",
                ContentBlock.LONG_TEXT,
                "Campus Pulse is more than a weekly gathering; it is a movement of young people passionately pursuing the presence of God.",
                100,
            ),
            (
                "Home",
                "home.about.copy",
                "About section copy",
                ContentBlock.LONG_TEXT,
                "Here, students find a safe space to grow, ask hard questions, discover calling, and build relationships that last beyond campus life.",
                110,
            ),
            ("Home", "home.about.card_text", "About image card text", ContentBlock.SHORT_TEXT, "Once a Pulser, always family.", 120),
            ("Home", "home.about.card_meta", "About image card meta", ContentBlock.SHORT_TEXT, "Est. 2024", 130),
            ("Home", "home.event_board.eyebrow", "Event board eyebrow", ContentBlock.SHORT_TEXT, "Upcoming Events", 140),
            ("Home", "home.event_board.title", "Event board title", ContentBlock.SHORT_TEXT, "Gatherings with a date and place.", 150),
            (
                "Home",
                "home.event_board.copy",
                "Event board copy",
                ContentBlock.LONG_TEXT,
                "Picnics, bonfires, services, fellowships, and other physical gatherings stay here so students know exactly where to go.",
                160,
            ),
            ("Home", "home.sunday_fellowship.image", "Sunday fellowship image URL", ContentBlock.URL, "", 170),
            ("Home", "home.sunday_fellowship.eyebrow", "Sunday fellowship eyebrow", ContentBlock.SHORT_TEXT, "Weekly Fellowship", 180),
            ("Home", "home.sunday_fellowship.title", "Sunday fellowship title", ContentBlock.SHORT_TEXT, "Sunday Fellowship", 190),
            (
                "Home",
                "home.sunday_fellowship.copy",
                "Sunday fellowship copy",
                ContentBlock.LONG_TEXT,
                "Every Sunday, the Campus Pulse family gathers for worship, Word, prayer, testimony, and fellowship. Come ready to encounter God, connect with people, and start the week with the family.",
                200,
            ),
            ("Home", "home.sunday_fellowship.time", "Sunday fellowship time", ContentBlock.SHORT_TEXT, "Every Sunday at 9:00 AM", 210),
            ("Home", "home.sunday_fellowship.location", "Sunday fellowship location", ContentBlock.SHORT_TEXT, "Christian Union, Ndejje University", 220),
            ("Home", "home.sunday_fellowship.button", "Sunday fellowship button", ContentBlock.SHORT_TEXT, "Plan your visit", 230),
            ("Home", "home.dance_class.image", "Dance class image URL", ContentBlock.URL, "", 240),
            ("Home", "home.dance_class.eyebrow", "Dance class eyebrow", ContentBlock.SHORT_TEXT, "New Class", 250),
            ("Home", "home.dance_class.title", "Dance class title", ContentBlock.SHORT_TEXT, "Dance class is now open.", 260),
            (
                "Home",
                "home.dance_class.copy",
                "Dance class copy",
                ContentBlock.LONG_TEXT,
                "Train, grow, and serve through movement. Campus Pulse Dance Class is for students who want to build skill, confidence, discipline, and worship expression in a family environment.",
                270,
            ),
            ("Home", "home.dance_class.schedule", "Dance class schedule", ContentBlock.SHORT_TEXT, "Weekly rehearsals and ministry training", 280),
            ("Home", "home.dance_class.button", "Dance class button", ContentBlock.SHORT_TEXT, "Join Dance Class", 290),
            ("Home", "home.events.eyebrow", "Events eyebrow", ContentBlock.SHORT_TEXT, "Gatherings", 320),
            ("Home", "home.events.title", "Events title", ContentBlock.SHORT_TEXT, "Moments that become markers.", 330),
            ("Home", "home.events.button", "Events button", ContentBlock.SHORT_TEXT, "View Events", 340),
            ("Home", "home.events.featured_label", "Featured event label", ContentBlock.SHORT_TEXT, "Featured Event", 350),
            ("Home", "home.events.featured_title", "Featured event fallback title", ContentBlock.SHORT_TEXT, "Bonfire Night", 360),
            (
                "Home",
                "home.events.featured_copy",
                "Featured event fallback copy",
                ContentBlock.LONG_TEXT,
                "Praise, worship, testimonies around the fire, Word, prayer, live band, poetry, and family fellowship.",
                370,
            ),
            ("Home", "home.events.featured_button", "Featured event button", ContentBlock.SHORT_TEXT, "Register Interest", 380),
            ("Home", "home.birthdays.eyebrow", "Birthdays eyebrow", ContentBlock.SHORT_TEXT, "Family Celebrations", 390),
            ("Home", "home.birthdays.title", "Birthdays title", ContentBlock.SHORT_TEXT, "Celebrate the Pulse family.", 400),
            (
                "Home",
                "home.birthdays.copy",
                "Birthdays copy",
                ContentBlock.LONG_TEXT,
                "Honor Campus Pulse members on their birthday with a message, prayer, gift, airtime, or any blessing the team can help coordinate.",
                410,
            ),
            ("Home", "home.birthdays.button", "Birthdays button", ContentBlock.SHORT_TEXT, "Send a birthday gift", 420),
            ("Home", "home.blog.eyebrow", "Blog section eyebrow", ContentBlock.SHORT_TEXT, "The Pulse Blog", 430),
            ("Home", "home.blog.title", "Blog section title", ContentBlock.SHORT_TEXT, "Stories, updates, and ministry life.", 440),
            (
                "Home",
                "home.blog.copy",
                "Blog section copy",
                ContentBlock.LONG_TEXT,
                "Announcements, semester reflections, ministry stories, and movement updates live here instead of being mixed with event registration cards.",
                450,
            ),
            ("Home", "home.store.eyebrow", "Store eyebrow", ContentBlock.SHORT_TEXT, "Campus Store", 460),
            ("Home", "home.store.title", "Store title", ContentBlock.SHORT_TEXT, "Wear the movement.", 470),
            (
                "Home",
                "home.store.copy",
                "Store copy",
                ContentBlock.LONG_TEXT,
                "Book Campus Pulse shirts, jumpers, hoodies, and ministry wear. The store team will confirm size, price, and collection details.",
                480,
            ),
            ("Home", "home.store.button", "Store button", ContentBlock.SHORT_TEXT, "Book merch", 490),
            ("Events", "events.colour.previous.image", "Colour Festival previous image URL", ContentBlock.URL, "", 10),
            ("Events", "events.colour.previous.title", "Colour Festival previous title", ContentBlock.SHORT_TEXT, "Colour Festival Highlights", 20),
            ("Events", "events.colour.previous.date", "Colour Festival previous date label", ContentBlock.SHORT_TEXT, "Previous Colour Festival", 30),
            (
                "Events",
                "events.colour.previous.copy",
                "Colour Festival previous intro",
                ContentBlock.LONG_TEXT,
                "The last Colour Festival brought students together for worship, games, creative moments, outreach, and joy across campus.",
                40,
            ),
            (
                "Events",
                "events.colour.previous.memory",
                "Colour Festival previous story",
                ContentBlock.LONG_TEXT,
                "Students came in white, left covered in colour, and carried home stories of worship, laughter, friendship, and bold campus witness.",
                50,
            ),
            ("Events", "events.mission.previous.photo_1.image", "Mission Week previous photo 1 URL", ContentBlock.URL, "", 60),
            ("Events", "events.mission.previous.photo_1.caption", "Mission Week previous photo 1 caption", ContentBlock.SHORT_TEXT, "Campus outreach", 70),
            ("Events", "events.mission.previous.photo_2.image", "Mission Week previous photo 2 URL", ContentBlock.URL, "", 80),
            ("Events", "events.mission.previous.photo_2.caption", "Mission Week previous photo 2 caption", ContentBlock.SHORT_TEXT, "Prayer and fellowship", 90),
            ("Events", "events.mission.previous.photo_3.image", "Mission Week previous photo 3 URL", ContentBlock.URL, "", 100),
            ("Events", "events.mission.previous.photo_3.caption", "Mission Week previous photo 3 caption", ContentBlock.SHORT_TEXT, "Serving together", 110),
            ("About", "about.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("About", "about.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "About Us", 20),
            ("About", "about.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Our Story. His Glory.", 30),
            (
                "About",
                "about.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "A generation awakened. A movement born on campus, echoing through eternity. This is the heartbeat of Campus Pulse.",
                40,
            ),
            ("About", "about.genesis.image", "Genesis image URL", ContentBlock.URL, "", 50),
            ("About", "about.genesis.eyebrow", "Genesis eyebrow", ContentBlock.SHORT_TEXT, "The Genesis", 60),
            ("About", "about.genesis.title", "Genesis title", ContentBlock.SHORT_TEXT, "It began as a stirring.", 70),
            (
                "About",
                "about.genesis.copy",
                "Genesis copy",
                ContentBlock.LONG_TEXT,
                "Rooted at Ndejje University, Campus Pulse was birthed from a simple, profound desire: to see students experience the raw, transformative power of God amidst the noise of campus life.",
                80,
            ),
            ("About", "about.vision.title", "Vision title", ContentBlock.SHORT_TEXT, "Our Vision", 90),
            (
                "About",
                "about.vision.copy",
                "Vision copy",
                ContentBlock.LONG_TEXT,
                "To raise a generation of bold, kingdom-minded leaders who transform their campuses and communities.",
                100,
            ),
            ("About", "about.mission.title", "Mission title", ContentBlock.SHORT_TEXT, "Our Mission", 110),
            (
                "About",
                "about.mission.copy",
                "Mission copy",
                ContentBlock.LONG_TEXT,
                "To ignite a relentless passion for Christ through deep fellowship, unapologetic truth, and empowered living.",
                120,
            ),
            ("About", "about.dna.eyebrow", "DNA eyebrow", ContentBlock.SHORT_TEXT, "The Pulse DNA", 130),
            ("About", "about.dna.title", "DNA title", ContentBlock.SHORT_TEXT, "The culture we carry.", 140),
            ("About", "about.stewards.eyebrow", "Stewards eyebrow", ContentBlock.SHORT_TEXT, "The Stewards", 150),
            ("About", "about.stewards.title", "Stewards title", ContentBlock.SHORT_TEXT, "Meet the voices leading the charge.", 160),
            ("About", "about.cta.eyebrow", "CTA eyebrow", ContentBlock.SHORT_TEXT, "Take Your Place", 170),
            ("About", "about.cta.title", "CTA title", ContentBlock.SHORT_TEXT, "Don't just watch. Join the movement.", 180),
            ("Gallery", "gallery.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Gallery", "gallery.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Life at Campus Pulse", 20),
            ("Gallery", "gallery.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Moments of Impact", 30),
            (
                "Gallery",
                "gallery.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Witness the movement. A visual archive of transformed lives, dynamic worship, and kingdom impact across campuses worldwide.",
                40,
            ),
            ("Ministries", "ministries.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Ministries", "ministries.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Ministries", 20),
            ("Ministries", "ministries.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Find your place in the family.", 30),
            (
                "Ministries",
                "ministries.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "We are one body with many parts. Discover where your gifts align with God's purpose. Every ministry is a vital pulse in this movement.",
                40,
            ),
            ("Ministries", "ministries.featured.image", "Featured ministry image URL", ContentBlock.URL, "", 50),
            ("Ministries", "ministries.featured.label", "Featured ministry label", ContentBlock.SHORT_TEXT, "Featured", 60),
            ("Ministries", "ministries.featured.title", "Featured ministry title", ContentBlock.SHORT_TEXT, "Kinetic Praise", 70),
            (
                "Ministries",
                "ministries.featured.copy",
                "Featured ministry copy",
                ContentBlock.LONG_TEXT,
                "The Dance Ministry is a frontline expression of joy and warfare. We use urban choreography, contemporary movement, and raw energy to communicate the Gospel and set atmospheres ablaze.",
                80,
            ),
            ("Ministries", "ministries.featured.button", "Featured ministry button", ContentBlock.SHORT_TEXT, "Join Movement", 90),
            ("Bible", "bible.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Word", 10),
            ("Bible", "bible.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Read scripture online.", 20),
            (
                "Bible",
                "bible.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Open a passage, move chapter by chapter, or search the verse you need for prayer, devotion, and study.",
                30,
            ),
            ("Contact", "contact.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Reach Out", 10),
            ("Contact", "contact.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The movement starts with a conversation.", 20),
            (
                "Contact",
                "contact.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Whether you need prayer, have questions about our ministries, or are ready to step into leadership, we want to hear from you.",
                30,
            ),
            ("Join", "join.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Join", "join.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Join the Family", 20),
            ("Join", "join.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Take your place in the movement.", 30),
            (
                "Join",
                "join.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Tell us where you are and how you want to connect. A steward will reach out with the next steps.",
                40,
            ),
            ("Leadership", "leadership.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Our Stewards", 10),
            ("Leadership", "leadership.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "Guiding & serving the pulse.", 20),
            (
                "Leadership",
                "leadership.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Meet the dedicated stewards committed to leading this generation into a deeper, authentic encounter with God. We lead from our knees.",
                30,
            ),
            ("Ministry Leaders", "ministry_leaders.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Ministry Leaders", "ministry_leaders.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Ministry Leaders", 20),
            ("Ministry Leaders", "ministry_leaders.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The hands serving the house.", 30),
            (
                "Ministry Leaders",
                "ministry_leaders.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "Meet the students and stewards carrying Campus Pulse through worship, prayer, media, hospitality, outreach, and every department of the movement.",
                40,
            ),
            ("Leadership", "leadership.leads.eyebrow", "Visionary leads eyebrow", ContentBlock.SHORT_TEXT, "Visionary Leads", 40),
            ("Leadership", "leadership.leads.title", "Visionary leads title", ContentBlock.SHORT_TEXT, "Leading the charge.", 50),
            ("Leadership", "leadership.team.eyebrow", "Core team eyebrow", ContentBlock.SHORT_TEXT, "The Core Team", 60),
            ("Leadership", "leadership.team.title", "Core team title", ContentBlock.SHORT_TEXT, "Department stewards.", 70),
            ("Devotions", "devotions.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Devotions", "devotions.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "Today's Word", 20),
            ("Devotions", "devotions.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The Art of Stillness.", 30),
            (
                "Devotions",
                "devotions.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                '"Be still, and know that I am God. I will be exalted among the nations, I will be exalted in the earth!"',
                40,
            ),
            ("Devotions", "devotions.hero.reference", "Hero scripture reference", ContentBlock.SHORT_TEXT, "Psalm 46:10", 50),
            ("Pulse Page", "pulse.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Pulse Page", "pulse.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Hub", 20),
            ("Pulse Page", "pulse.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The Pulse", 30),
            (
                "Pulse Page",
                "pulse.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "The digital heartbeat of Campus Pulse: devotionals, testimonies, announcements, scripture, prayer focus, and movement updates.",
                40,
            ),
            ("Alumni", "alumni.hero.image", "Hero background image URL", ContentBlock.URL, "", 10),
            ("Alumni", "alumni.hero.eyebrow", "Hero eyebrow", ContentBlock.SHORT_TEXT, "The Movement Continues", 20),
            ("Alumni", "alumni.hero.kicker", "Hero family line", ContentBlock.SHORT_TEXT, "Once a Pulser, Always Family.", 30),
            ("Alumni", "alumni.hero.title", "Hero title", ContentBlock.SHORT_TEXT, "The campus changes. The family remains.", 40),
            (
                "Alumni",
                "alumni.hero.copy",
                "Hero copy",
                ContentBlock.LONG_TEXT,
                "You were formed here. Now, you lead out there. Reconnect with the movement, invest in the next generation, and ensure the pulse never stops.",
                50,
            ),
            ("Alumni", "alumni.story.eyebrow", "Story eyebrow", ContentBlock.SHORT_TEXT, "Our Alumni Story", 60),
            ("Alumni", "alumni.story.title", "Story title", ContentBlock.SHORT_TEXT, "Graduation is not goodbye.", 70),
            (
                "Alumni",
                "alumni.story.copy",
                "Story copy",
                ContentBlock.LONG_TEXT,
                "Graduation may mark the end of university life, but it should never mark the end of the relationships, spiritual family, and Kingdom purpose developed through Campus Pulse.",
                80,
            ),
            ("Alumni", "alumni.join.title", "Join section title", ContentBlock.SHORT_TEXT, "You may have left campus. But you never left the family.", 90),
            (
                "Alumni",
                "alumni.join.copy",
                "Join section copy",
                ContentBlock.LONG_TEXT,
                "Stay connected. Share your journey. Mentor another generation. Continue carrying the Pulse.",
                100,
            ),
        ]
        pulse_blog_seed_posts = [
            (
                "welcome-september",
                "Welcome September",
                "https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg",
                "Blog Update",
                "Welcome to September",
                "A new month for connection, growth, worship, and family.",
                "Campus Pulse Team",
                "4 min read",
                "September is more than another page on the calendar for Campus Pulse. It is a fresh invitation to gather, grow, serve, and carry the presence of God into ordinary campus life.\n\nThis month, we are leaning into connection: welcoming new students, strengthening friendships, making room for ministry teams to serve with joy, and helping every student find a place in the family.\n\nAs the semester moves, stay close to the Pulse. Watch for fellowship updates, ministry moments, devotionals, dance class, prayer gatherings, and opportunities to serve. You are not just invited to attend; you are invited to belong.",
            ),
            (
                "mission-week-story",
                "Mission Week",
                "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png",
                "Mission Story",
                "Mission Week: Why We Go",
                "What Mission Week means, what God did, and how students are learning to serve beyond the room.",
                "Campus Pulse Outreach",
                "5 min read",
                "Mission Week is one of the ways Campus Pulse remembers that ministry does not end when the service closes. We pray, serve, speak, listen, and step into the real spaces where students need hope.\n\nDuring Mission Week, the family moves together through outreach, prayer walks, gospel conversations, practical service, and moments of encouragement. It trains students to carry compassion with courage and truth with love.\n\nEvery semester, Mission Week gives us a rhythm of obedience. We look back at what God has done, prepare for what is ahead, and welcome every willing student to participate in the work of reaching people with Christ.",
            ),
            (
                "ministry-stories",
                "Ministry stories",
                "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-3.png",
                "Ministry Stories",
                "Life Inside the Departments",
                "Stories from dance, worship, hospitality, prayer, media, outreach, and leadership teams.",
                "Campus Pulse Ministries",
                "6 min read",
                "Campus Pulse is one family with many serving hands. Every department carries a different expression of the same heartbeat: worship, discipleship, welcome, prayer, creativity, care, and leadership.\n\nDance helps students express worship through movement. Worship leads the room into surrender. Hospitality makes people feel seen. Media preserves the story. Outreach takes the family beyond itself. Leadership keeps the vision steady.\n\nThese ministry stories help students understand where they can serve, grow, and belong. Your gift has a place here, and your service can become part of someone else's testimony.",
            ),
        ]
        blog_order = 50
        for slug, label_prefix, image, category, title, excerpt, author, read_time, body in pulse_blog_seed_posts:
            for suffix, label, content_type, value in [
                ("image", f"{label_prefix} image URL", ContentBlock.URL, image),
                ("category", f"{label_prefix} category", ContentBlock.SHORT_TEXT, category),
                ("title", f"{label_prefix} title", ContentBlock.SHORT_TEXT, title),
                ("excerpt", f"{label_prefix} excerpt", ContentBlock.LONG_TEXT, excerpt),
                ("author", f"{label_prefix} author", ContentBlock.SHORT_TEXT, author),
                ("read_time", f"{label_prefix} read time", ContentBlock.SHORT_TEXT, read_time),
                ("body", f"{label_prefix} full story", ContentBlock.LONG_TEXT, body),
            ]:
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.{suffix}", label, content_type, value, blog_order))
                blog_order += 10
        pulse_blog_memory_defaults = {
            "welcome-september": {
                "label": "Welcome September",
                "intro": "A few simple memories from the month we are stepping into together.",
                "photos": [
                    ("https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg", "Welcome to September"),
                    ("https://campus-pulse-lac.vercel.app/static/img/posters/freshers-picnic-2026.jpg", "Freshers picnic invitation"),
                    ("https://campus-pulse-lac.vercel.app/static/img/posters/dance-class-2026.jpeg", "Dance class opening"),
                ],
                "videos": [
                    ("September welcome recap", "", "https://campus-pulse-lac.vercel.app/static/img/posters/welcome-september-2026.jpeg"),
                    ("Family moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/campus-pulse-home-2.png"),
                ],
            },
            "mission-week-story": {
                "label": "Mission Week",
                "intro": "These memories help the story feel real, not just announced.",
                "photos": [
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png", "Campus outreach"),
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-4.png", "Prayer and fellowship"),
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-5.png", "Serving together"),
                ],
                "videos": [
                    ("Mission Week highlights", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-3.png"),
                    ("Prayer walk moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/events-campus-pulse-4.png"),
                ],
            },
            "ministry-stories": {
                "label": "Ministry stories",
                "intro": "A look at the people, teams, and quiet work behind the ministry.",
                "photos": [
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-1.png", "Serving through movement"),
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-2.png", "Prayer before ministry"),
                    ("https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-3.png", "Media and storytelling"),
                ],
                "videos": [
                    ("Ministry team moments", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-1.png"),
                    ("Behind the service", "", "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-2.png"),
                ],
            },
        }
        blog_order = 260
        for slug, defaults in pulse_blog_memory_defaults.items():
            label_prefix = defaults["label"]
            content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_intro", f"{label_prefix} memory intro", ContentBlock.LONG_TEXT, defaults["intro"], blog_order))
            blog_order += 10
            for index, (image, caption) in enumerate(defaults["photos"], start=1):
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_photo_{index}.image", f"{label_prefix} memory photo {index} URL", ContentBlock.URL, image, blog_order))
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_photo_{index}.caption", f"{label_prefix} memory photo {index} caption", ContentBlock.SHORT_TEXT, caption, blog_order + 1))
                blog_order += 10
            for index, (title, url, thumbnail) in enumerate(defaults["videos"], start=1):
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.title", f"{label_prefix} memory video {index} title", ContentBlock.SHORT_TEXT, title, blog_order))
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.url", f"{label_prefix} memory video {index} URL", ContentBlock.URL, url, blog_order + 1))
                content_blocks.append(("Pulse Page", f"pulse.blog.{slug}.memory_video_{index}.thumbnail", f"{label_prefix} memory video {index} thumbnail URL", ContentBlock.URL, thumbnail, blog_order + 2))
                blog_order += 10
        for page, key, label, content_type, value, order in content_blocks:
            block, created = ContentBlock.objects.get_or_create(
                key=key,
                defaults={
                    "page": page,
                    "label": label,
                    "content_type": content_type,
                    "value": value,
                    "display_order": order,
                },
            )
            if not created:
                block.page = page
                block.label = label
                block.content_type = content_type
                block.display_order = order
                block.save(update_fields=["page", "label", "content_type", "display_order", "updated_at"])

        merch_items = [
            {
                "name": "Campus Pulse Tee",
                "category": "shirt",
                "price_display": "Price on confirmation",
                "front_image_url": "https://campus-pulse-lac.vercel.app/static/img/merch/campus-pulse-tee-front.png",
                "back_image_url": "https://campus-pulse-lac.vercel.app/static/img/merch/campus-pulse-tee-back.png",
                "description": "Official ministry shirt for gatherings, outreach, and campus events.",
                "available_sizes": "S, M, L, XL, XXL",
                "display_order": 1,
            },
            {
                "name": "Pulse Jumper",
                "category": "jumper",
                "price_display": "Price on confirmation",
                "front_image_url": "https://campus-pulse-lac.vercel.app/static/img/merch/pulse-jumper-front.png",
                "back_image_url": "https://campus-pulse-lac.vercel.app/static/img/merch/pulse-jumper-back.png",
                "description": "Warm ministry wear for services, rehearsals, and campus fellowship.",
                "available_sizes": "S, M, L, XL",
                "display_order": 2,
            },
        ]
        for item in merch_items:
            MerchandiseItem.objects.get_or_create(
                name=item["name"],
                defaults={**item, "is_active": True},
            )

        leaders = [
            {
                "name": "David O.",
                "role": "visionary",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/about-campus-pulse-4.png",
                "biography": "David helps carry the vision of Campus Pulse, guiding students toward bold faith, service, and kingdom impact on campus.",
                "responsibilities": "Vision casting\nLeadership oversight\nCampus strategy\nStudent discipleship",
                "phone": "+256700100101",
                "whatsapp": "+256700100101",
                "email": "david@campuspulse.org",
                "academic_year": "2026",
                "display_order": 1,
            },
            {
                "name": "Sarah M.",
                "role": "pastor",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/about-campus-pulse-5.png",
                "biography": "Sarah shepherds students with care, prayer, and practical support so no one walks the campus journey alone.",
                "responsibilities": "Pastoral care\nPrayer support\nStudent follow-up\nNew member care",
                "phone": "+256700100102",
                "whatsapp": "+256700100102",
                "email": "sarah@campuspulse.org",
                "academic_year": "2026",
                "display_order": 2,
            },
            {
                "name": "Elijah K.",
                "role": "worship",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/about-campus-pulse-6.png",
                "biography": "Elijah leads the worship expression of the movement, helping students encounter God through music, excellence, and surrender.",
                "responsibilities": "Worship team leadership\nRehearsals\nService flow\nCreative direction",
                "phone": "+256700100103",
                "whatsapp": "+256700100103",
                "email": "elijah@campuspulse.org",
                "academic_year": "2026",
                "display_order": 3,
            },
            {
                "name": "Joy N.",
                "role": "creative",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/about-campus-pulse-7.png",
                "biography": "Joy shapes the creative voice of Campus Pulse through storytelling, media, design, and moments that help the movement be seen clearly.",
                "responsibilities": "Media direction\nVisual storytelling\nContent planning\nCreative team care",
                "phone": "+256700100104",
                "whatsapp": "+256700100104",
                "email": "joy@campuspulse.org",
                "academic_year": "2026",
                "display_order": 4,
            },
        ]
        for leader in leaders:
            obj, created = Leader.objects.get_or_create(name=leader["name"], defaults={**leader, "current": True})
            if created:
                continue
            for field in ["role", "academic_year", "display_order"]:
                setattr(obj, field, leader[field])
            if not obj.photo_url:
                obj.photo_url = leader["photo_url"]
            if not obj.biography:
                obj.biography = leader["biography"]
            if not obj.responsibilities:
                obj.responsibilities = leader["responsibilities"]
            if not obj.phone:
                obj.phone = leader["phone"]
            if not obj.whatsapp:
                obj.whatsapp = leader["whatsapp"]
            if not obj.email:
                obj.email = leader["email"]
            obj.current = True
            obj.save()

        alumni_profiles = [
            {
                "full_name": "Alumni Member 2026",
                "graduation_year": 2026,
                "course": "Executive Team",
                "former_ministry_role": "Campus Pulse Alumni",
                "current_profession": "Serving beyond campus",
                "organization": "Campus Pulse Family",
                "location": "Uganda",
                "phone": "+256700200101",
                "whatsapp": "+256700200101",
                "email": "alumni2026@campuspulse.org",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/alumni-campus-pulse-2.png",
                "support_areas": "Mentorship, Prayer, Alumni Events",
                "short_biography": "Part of the Campus Pulse family, carrying the heartbeat beyond university.",
                "testimony": "Campus Pulse shaped a life of faith, service, and leadership that continues beyond university.",
                "public_profile_consent": True,
                "public_photo_consent": True,
                "public_testimony_consent": True,
                "featured_alumni": True,
            },
            {
                "full_name": "Alumni Journey 2025",
                "graduation_year": 2025,
                "course": "Beyond Campus",
                "former_ministry_role": "Legacy Story",
                "current_profession": "Professional and ministry support",
                "organization": "Campus Pulse Alumni Network",
                "location": "Uganda",
                "phone": "+256700200102",
                "whatsapp": "+256700200102",
                "email": "alumni2025@campuspulse.org",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/alumni-campus-pulse-1.png",
                "support_areas": "Career, Opportunities, Fellowship",
                "short_biography": "A reminder that graduation is not goodbye; the family continues beyond campus.",
                "testimony": "The relationships and purpose found in Campus Pulse continue to shape life after university.",
                "public_profile_consent": True,
                "public_photo_consent": True,
                "public_testimony_consent": True,
                "featured_alumni": False,
            },
            {
                "full_name": "Shared Memory 2024",
                "graduation_year": 2024,
                "course": "Campus Pulse Impact",
                "former_ministry_role": "Alumni Testimony",
                "current_profession": "Kingdom influence beyond campus",
                "organization": "Campus Pulse Alumni Network",
                "location": "Uganda",
                "phone": "+256700200103",
                "whatsapp": "+256700200103",
                "email": "alumni2024@campuspulse.org",
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-3.png",
                "support_areas": "Prayer, Testimonies, Events",
                "short_biography": "Every generation has stories worth preserving for those coming after them.",
                "testimony": "Campus Pulse gave us a spiritual family and a place to grow in purpose.",
                "public_profile_consent": True,
                "public_photo_consent": True,
                "public_testimony_consent": True,
                "featured_alumni": False,
            },
        ]
        for profile in alumni_profiles:
            obj, created = AlumniProfile.objects.get_or_create(
                full_name=profile["full_name"],
                graduation_year=profile["graduation_year"],
                defaults=profile,
            )
            if not created:
                for field in ["phone", "whatsapp", "email"]:
                    if not getattr(obj, field):
                        setattr(obj, field, profile[field])
                obj.save()

        ministries = [
            {
                "name": "Dance Ministry",
                "description": "Expressing faith, creativity, and Kingdom joy through movement.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-1.png",
            },
            {
                "name": "Worship Ministry",
                "description": "Leading the Campus Pulse family into passionate, Christ-centered worship.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-2.png",
            },
            {
                "name": "Prayer Ministry",
                "description": "Standing in the gap for students, leaders, and campus revival.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-3.png",
            },
            {
                "name": "Evangelism & Outreach",
                "description": "Carrying the gospel with courage, love, and practical service.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-4.png",
            },
            {
                "name": "Media & Communications",
                "description": "Telling the Campus Pulse story with excellence and clarity.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-5.png",
            },
            {
                "name": "Mentorship",
                "description": "Helping students discover purpose and grow through intentional discipleship.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/ministries-campus-pulse-6.png",
            },
            {
                "name": "Hospitality",
                "description": "Creating a warm family atmosphere where every student feels seen.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/about-campus-pulse-2.png",
            },
            {
                "name": "Leadership Development",
                "description": "Raising servant leaders for campus and Kingdom influence.",
                "thumbnail": "https://campus-pulse-lac.vercel.app/static/img/stitch/leadership-campus-pulse-3.png",
            },
        ]
        for item in ministries:
            ministry, _ = Ministry.objects.get_or_create(
                name=item["name"],
                defaults={
                    "description": item["description"],
                    "image_url": item["thumbnail"],
                    "video_title": f"{item['name']} in action",
                    "video_thumbnail_url": item["thumbnail"],
                    "culture_video_title": "Meet the serving team",
                    "culture_video_thumbnail_url": item["thumbnail"],
                    "growth_video_title": "See how students grow here",
                    "growth_video_thumbnail_url": item["thumbnail"],
                },
            )
            updates = []
            for field, value in {
                "video_title": f"{item['name']} in action",
                "video_thumbnail_url": item["thumbnail"],
                "culture_video_title": "Meet the serving team",
                "culture_video_thumbnail_url": item["thumbnail"],
                "growth_video_title": "See how students grow here",
                "growth_video_thumbnail_url": item["thumbnail"],
                "image_url": item["thumbnail"],
            }.items():
                if not getattr(ministry, field):
                    setattr(ministry, field, value)
                    updates.append(field)
            if updates:
                updates.append("updated_at")
                ministry.save(update_fields=updates)

        events = [
            {
                "title": "Freshers Picnic Hangout",
                "event_type": "fellowship",
                "description": "Games, praise, snacks, open mic, music, worship, and freshers fellowship.",
                "date": date(2026, 9, 19),
                "start_time": time(16, 0),
                "end_time": None,
                "venue": "Chapel Grounds",
                "poster_url": "https://campus-pulse-lac.vercel.app/static/img/posters/freshers-picnic-2026.jpg",
                "featured": False,
            },
            {
                "title": "Bonfire Night",
                "event_type": "bonfire",
                "description": "Praise, Word, testimonies around the fire, poetry, prayer, and fellowship.",
                "date": date(2026, 10, 16),
                "start_time": time(19, 0),
                "end_time": time(23, 0),
                "venue": "Behind Chapel Grounds",
                "poster_url": "https://campus-pulse-lac.vercel.app/static/img/posters/campus-bonfire-night-2026.jpg",
                "featured": True,
            },
            {
                "title": "Colour Festival",
                "event_type": "festival",
                "description": "A joyful creative gathering celebrating faith, friendship, and campus energy.",
                "date": date.today() + timedelta(days=14),
                "start_time": time(18, 0),
                "end_time": None,
                "venue": "Christian Union, Ndejje University",
                "poster_url": "",
                "featured": False,
            },
            {
                "title": "Mission Week",
                "event_type": "mission",
                "description": "A week of outreach, service, prayer walks, and gospel conversations.",
                "date": date.today() + timedelta(days=21),
                "start_time": time(18, 0),
                "end_time": None,
                "venue": "Christian Union, Ndejje University",
                "poster_url": "",
                "featured": False,
            },
            {
                "title": "Christmas Carol",
                "event_type": "worship",
                "description": "A worshipful celebration of Christ with music, scripture, and family.",
                "date": date.today() + timedelta(days=28),
                "start_time": time(18, 0),
                "end_time": None,
                "venue": "Christian Union, Ndejje University",
                "poster_url": "",
                "featured": False,
            },
        ]
        for item in events:
            Event.objects.get_or_create(
                slug=slugify(item["title"]),
                defaults={
                    "title": item["title"],
                    "short_description": item["description"],
                    "full_description": f"Demo content for {item['title']}. Replace with official event details in the dashboard.",
                    "event_type": item["event_type"],
                    "date": item["date"],
                    "start_time": item["start_time"],
                    "end_time": item["end_time"],
                    "venue": item["venue"],
                    "poster_url": item["poster_url"],
                    "registration_required": item["title"] in ["Bonfire Night", "Freshers Picnic Hangout"],
                    "status": "registration_open" if item["title"] in ["Bonfire Night", "Freshers Picnic Hangout"] else "upcoming",
                    "featured_event": item["featured"],
                },
            )

        gallery_items = [
            {
                "caption": "Night of Encounter",
                "category": "sunday_services",
                "date": date(2024, 10, 12),
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-2.png",
                "featured": True,
            },
            {
                "caption": "Rhythm & Praise",
                "category": "dance_outreach",
                "date": date(2024, 10, 5),
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-3.png",
                "featured": True,
            },
            {
                "caption": "Love in Motion",
                "category": "mission_week",
                "date": date(2024, 9, 30),
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-4.png",
                "featured": False,
            },
            {
                "caption": "Autumn Welcome BBQ",
                "category": "fellowships",
                "date": date(2024, 9, 28),
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-5.png",
                "featured": False,
            },
            {
                "caption": "Campus Fellowship",
                "category": "fellowships",
                "date": date(2024, 9, 22),
                "photo_url": "https://campus-pulse-lac.vercel.app/static/img/stitch/gallery-campus-pulse-6.png",
                "featured": False,
            },
        ]
        for item in gallery_items:
            gallery_item, created = GalleryItem.objects.get_or_create(
                caption=item["caption"],
                date=item["date"],
                defaults=item,
            )
            if not created and not gallery_item.photo_url:
                gallery_item.photo_url = item["photo_url"]
                gallery_item.category = item["category"]
                gallery_item.featured = item["featured"]
                gallery_item.save(update_fields=["photo_url", "category", "featured", "updated_at"])

        Devotional.objects.get_or_create(
            slug="let-no-one-despise-your-youth",
            defaults={
                "title": "Let No One Despise Your Youth",
                "scripture_reference": "1 Timothy 4:12",
                "scripture_text": "Be an example to the believers in word, in conduct, in love, in spirit, in faith, in purity.",
                "content": "Demo devotional content for development.",
                "author": "Campus Pulse Team",
                "publication_date": date.today(),
                "status": "published",
                "featured": True,
            },
        )

        Testimony.objects.get_or_create(
            title="God Met Me on Campus",
            defaults={
                "name": "Demo Student",
                "testimony": "Demo testimony content. Only approved testimonies are public.",
                "date": date.today(),
                "approved": True,
                "featured": True,
                "category": "campus_life",
            },
        )

        self.stdout.write(self.style.SUCCESS("Campus Pulse demo data loaded."))
