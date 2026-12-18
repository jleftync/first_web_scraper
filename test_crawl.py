import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html, extract_page_data
from bs4 import BeautifulSoup, Tag

class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    
    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)
    
    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_hsecond(self):
        input_body = "<html><body><h2>Let's do this</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Let's do this"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_not_there(self):
        input_body = "<html><body></body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)
  
    def test_get_first_paragraph_from_html_main_priority_not_there(self):
        input_body = """<html><body>
            <main>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = ""

    def test_get_first_paragraph_from_html_main_muscle_memory(self):
        input_body = """<html><body>
           
            <main>
                <p>Boot dev builds muscle memory</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Boot dev builds muscle memory"

    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)
    
    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)
     
    def test_extract_page_data_basico(self):
        input_url = "https://crawler-test2.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the second paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test2.com",
            "heading": "Test Title",
            "first_paragraph": "This is the second paragraph.",   
            "outgoing_links": ["https://crawler-test2.com/link1"], 
            "image_urls": ["https://crawler-test2.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)
    
    def test_extract_page_data_no_heading(self):
        html = """
        <html><body>
            <p>Only paragraph.</p>
            <a href="/about">About</a>
        </body></html>
        """
        result = extract_page_data(html, "https://example.com")

        self.assertEqual(result["heading"], "")
        self.assertEqual(result["first_paragraph"], "Only paragraph.")
        self.assertEqual(result["outgoing_links"], ["https://example.com/about"])
        self.assertEqual(result["image_urls"], [])


    def test_extract_page_data_no_paragraph(self):
        html = """
        <html><body>
            <h1>Welcome</h1>
            <a href="/contact">Contact</a>
        </body></html>
        """
        result = extract_page_data(html, "https://example.com")

        self.assertEqual(result["heading"], "Welcome")
        self.assertEqual(result["first_paragraph"], "")
    
    def test_extract_page_data_no_links_or_images(self):
        html = """
        <html><body>
            <h1>Simple Page</h1>
            <p>Hello world.</p>
        </body></html>
        """
        result = extract_page_data(html, "https://example.com")

        self.assertEqual(result["outgoing_links"], [])
        self.assertEqual(result["image_urls"], [])


    def test_extract_page_data_multiple_links_and_images(self):
        html = """
        <html><body>
            <h1>Gallery</h1>
            <p>Welcome to the gallery.</p>
            <a href="/one">One</a>
            <a href="/two">Two</a>
            <img src="/first.jpg">
            <img src="/second.png">
        </body></html>
        """
        result = extract_page_data(html, "https://example.com")

        self.assertEqual(
            result["outgoing_links"],
            ["https://example.com/one", "https://example.com/two"]
        )
        self.assertEqual(
            result["image_urls"],
            ["https://example.com/first.jpg", "https://example.com/second.png"]
        )


    def test_extract_page_data_absolute_urls(self):
        html = """
        <html><body>
            <h1>External Links</h1>
            <p>External resources.</p>
            <a href="https://other.com/page">Other site</a>
            <img src="https://images.com/photo.jpg">
        </body></html>
        """
        result = extract_page_data(html, "https://example.com")

        self.assertEqual(
            result["outgoing_links"],
            ["https://other.com/page"]
        )
        self.assertEqual(
            result["image_urls"],
            ["https://images.com/photo.jpg"]
        )


    def test_extract_page_data_empty_html(self):
        result = extract_page_data("", "https://example.com")

        self.assertEqual(result["heading"], "")
        self.assertEqual(result["first_paragraph"], "")
        self.assertEqual(result["outgoing_links"], [])
        self.assertEqual(result["image_urls"], [])


    def test_extract_page_data_relative_paths(self):
        html = """
        <html><body>
            <h1>Relative Paths</h1>
            <p>Testing nested paths.</p>
            <a href="about/team">Team</a>
            <img src="../images/photo.jpg">
        </body></html>
        """
        result = extract_page_data(
            html,
            "https://example.com/blog/article"
        )

        self.assertEqual(
            result["outgoing_links"],
            ["https://example.com/blog/about/team"]
        )
        self.assertEqual(
            result["image_urls"],
            ["https://example.com/images/photo.jpg"]
        )
 
     

if __name__ == "__main__":
    unittest.main()
