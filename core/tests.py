from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User
from research.models import ResearchCategory, ResearchPaper, ResearchBookmark
from articles.models import ArticleCategory, Article
from events.models import Event, EventRegistration
from education.models import EducationalResource, Quiz, QuizQuestion, QuizOption
from contact.models import ContactMessage
from datetime import date, timedelta
from django.utils import timezone


class PolarPortalFullSuiteTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Users
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin@test.org',
            password='Password123!',
            role=User.ROLE_RESEARCHER
        )

        self.regular_user = User.objects.create_user(
            username='scholar_test',
            email='scholar@test.org',
            password='Password123!',
            role=User.ROLE_STUDENT,
            first_name='Marie',
            last_name='Curie'
        )

        # Category & Paper
        self.category = ResearchCategory.objects.create(name='Glaciology Test', slug='glaciology-test')
        self.paper = ResearchPaper.objects.create(
            title='Antarctic Bedrock Topography and Ice Stream Dynamics',
            slug='antarctic-bedrock-topography',
            authors='Dr. Test Scientist',
            category=self.category,
            publication_date=date(2026, 1, 1),
            abstract='A test abstract on subglacial bedrock topography.',
            keywords='bedrock, ice stream, Antarctica',
            is_published=True
        )

        # Article Category & Article
        self.art_cat = ArticleCategory.objects.create(name='Climate News', slug='climate-news')
        self.article = Article.objects.create(
            title='Southern Ocean Sea Ice Minimum Reached',
            slug='southern-ocean-sea-ice-minimum',
            author=self.regular_user,
            author_name='Marie Curie',
            category=self.art_cat,
            excerpt='Short summary of sea ice minimum.',
            content='Full detailed scientific text describing satellite observations.',
            is_published=True
        )

        # Educational Resource & Quiz
        self.edu_res = EducationalResource.objects.create(
            title='Polar Climate System Worksheet',
            slug='polar-climate-system-worksheet',
            resource_type=EducationalResource.TYPE_WORKSHEET,
            target_audience=EducationalResource.AUDIENCE_K12,
            subject_area='Atmospheric Science',
            description='Test worksheet for students.',
            is_featured=True
        )
        self.quiz = Quiz.objects.create(
            title='Basic Cryosphere Quiz',
            slug='basic-cryosphere-quiz',
            description='Test quiz description.',
            difficulty=Quiz.DIFF_BEGINNER
        )
        self.q1 = QuizQuestion.objects.create(
            quiz=self.quiz,
            question_text='Does ice float on water?',
            explanation='Ice is less dense than liquid water due to crystalline hydrogen bonding.',
            order=1
        )
        self.opt1 = QuizOption.objects.create(question=self.q1, option_text='Yes', is_correct=True)
        self.opt2 = QuizOption.objects.create(question=self.q1, option_text='No', is_correct=False)

        # Event
        self.event = Event.objects.create(
            title='Global Polar Symposium 2026',
            slug='global-polar-symposium-2026',
            event_type=Event.TYPE_CONFERENCE,
            start_date=timezone.now() + timedelta(days=5),
            end_date=timezone.now() + timedelta(days=6),
            location='Virtual Global Broadcast',
            description='Symposium on polar science.',
            max_attendees=100
        )

    def test_public_pages_load(self):
        """Verify home, about, knowledge hub, research list, articles, gallery, education, events, contact load with 200 OK."""
        urls = [
            reverse('home'),
            reverse('about'),
            reverse('knowledge_hub'),
            reverse('research:paper_list'),
            reverse('articles:article_list'),
            reverse('media_gallery:media_list'),
            reverse('education:education_list'),
            reverse('events:event_list'),
            reverse('contact:contact'),
            reverse('login'),
            reverse('admin_login'),
            reverse('register'),
            reverse('admin_register'),
        ]
        for url in urls:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"URL {url} failed with status {res.status_code}")

    def test_user_registration(self):
        """Test regular scholar/user registration creates non-staff user and redirects to dashboard."""
        res = self.client.post(
            reverse('register'),
            {
                'action_type': 'user',
                'full_name': 'Amundsen Explorer',
                'username': 'amundsen',
                'email': 'amundsen@polar.org',
                'role': 'researcher',
                'institution': 'Norwegian Polar Institute',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!'
            },
            follow=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(User.objects.filter(username='amundsen').exists())
        new_user = User.objects.get(username='amundsen')
        self.assertFalse(new_user.is_staff)

    def test_admin_registration_with_key(self):
        """Test admin registration with authorized security key creates staff user and redirects to admin portal."""
        res = self.client.post(
            reverse('admin_register'),
            {
                'action_type': 'admin',
                'full_name': 'Commander Scott',
                'username': 'cmdr_scott',
                'email': 'scott@missioncontrol.org',
                'admin_access_code': 'POLAR-ADMIN-2026',
                'institution': 'Consortium Mission Control',
                'department': 'Operations',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!'
            },
            follow=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(User.objects.filter(username='cmdr_scott').exists())
        admin_user = User.objects.get(username='cmdr_scott')
        self.assertTrue(admin_user.is_staff)
        self.assertContains(res, 'Administrative Mission Control')

    def test_admin_registration_invalid_key_fails(self):
        """Test admin registration fails with incorrect security key."""
        res = self.client.post(
            reverse('admin_register'),
            {
                'action_type': 'admin',
                'full_name': 'Hacker Impersonator',
                'username': 'fake_admin',
                'email': 'fake@unknown.org',
                'admin_access_code': 'WRONG-KEY',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!'
            }
        )
        self.assertEqual(res.status_code, 200)
        self.assertFalse(User.objects.filter(username='fake_admin').exists())
        self.assertContains(res, 'Invalid Security Key')

    def test_admin_login_rejects_non_staff(self):
        """Test that attempting to log in via admin login with a non-staff account is blocked."""
        res = self.client.post(
            reverse('admin_login'),
            {
                'action_type': 'admin',
                'username': 'scholar_test',
                'password': 'Password123!'
            },
            follow=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Access Restricted')

    def test_research_detail_and_pdf_download(self):
        """Test paper detail view and dynamic PDF download report generation."""
        detail_res = self.client.get(reverse('research:paper_detail', kwargs={'slug': self.paper.slug}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'Antarctic Bedrock Topography')

        download_res = self.client.get(reverse('research:download_paper', kwargs={'slug': self.paper.slug}))
        self.assertEqual(download_res.status_code, 200)
        self.assertEqual(download_res['Content-Type'], 'application/pdf')
        self.assertTrue(len(download_res.content) > 1000)

        # Ensure download count incremented
        self.paper.refresh_from_db()
        self.assertEqual(self.paper.downloads_count, 1)

    def test_interactive_quiz_submission(self):
        """Test taking a quiz, submitting correct option, and receiving pass certificate."""
        res = self.client.post(
            reverse('education:quiz_detail', kwargs={'slug': self.quiz.slug}),
            {f'question_{self.q1.id}': self.opt1.id}
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Congratulations! You Passed!')
        self.assertContains(res, 'Ice is less dense than liquid water')

    def test_event_registration(self):
        """Test event registration, ticket code generation, and duplicate prevention."""
        res = self.client.post(
            reverse('events:event_register', kwargs={'slug': self.event.slug}),
            {
                'full_name': 'Nansen Explorer',
                'email': 'nansen@polar.org',
                'institution': 'Fram Institute',
                'attendance_mode': 'Virtual Online'
            },
            follow=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(EventRegistration.objects.filter(email='nansen@polar.org', event=self.event).exists())
        reg = EventRegistration.objects.get(email='nansen@polar.org', event=self.event)
        self.assertTrue(reg.ticket_code.startswith('POLAR-'))

        # Duplicate registration should warn and preserve ticket
        res2 = self.client.post(
            reverse('events:event_register', kwargs={'slug': self.event.slug}),
            {
                'full_name': 'Nansen Explorer',
                'email': 'nansen@polar.org',
                'institution': 'Fram Institute',
                'attendance_mode': 'Virtual Online'
            },
            follow=True
        )
        self.assertEqual(res2.status_code, 200)
        self.assertContains(res2, 'You are already registered for this event')

    def test_contact_form_submission(self):
        """Test contact form saves to database."""
        res = self.client.post(
            reverse('contact:contact'),
            {
                'name': 'Prof. Arctic',
                'email': 'arctic@institute.org',
                'department': 'collaboration',
                'subject': 'Collaborative Drone Survey',
                'message': 'We would like to propose a joint UAV survey over the Ronne Ice Shelf.'
            },
            follow=True
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(ContactMessage.objects.filter(email='arctic@institute.org').exists())

    def test_role_based_access_control(self):
        """Regular users must NOT be able to access /admin-portal/, but staff CAN."""
        # Anonymous user redirected to login
        res_anon = self.client.get(reverse('admin_portal:dashboard'))
        self.assertEqual(res_anon.status_code, 302)

        # Regular user redirected away from admin portal
        self.client.login(username='scholar_test', password='Password123!')
        res_user = self.client.get(reverse('admin_portal:dashboard'))
        self.assertEqual(res_user.status_code, 302)

        # Regular user CAN access user portal dashboard
        res_portal = self.client.get(reverse('user_portal:dashboard'))
        self.assertEqual(res_portal.status_code, 200)
        self.assertContains(res_portal, 'Marie Curie')

        # Staff user CAN access admin portal
        self.client.logout()
        self.client.login(username='admin_test', password='Password123!')
        res_admin = self.client.get(reverse('admin_portal:dashboard'))
        self.assertEqual(res_admin.status_code, 200)
        self.assertContains(res_admin, 'Administrative Mission Control')
