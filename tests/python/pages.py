from playwright.sync_api import expect


class Workspace:
    def __init__(self, page):
        self.page = page
    def ready(self):
        self.page.wait_for_selector('body[data-ready=true]')
    def button(self, name):
        return self.page.get_by_role('button', name=name, exact=True)
    def click(self, name):
        self.button(name).click()
        self.ready()
    def fill(self, label, value):
        self.page.get_by_label(label, exact=True).fill(value)
    def select(self, label, value):
        self.page.get_by_label(label, exact=True).select_option(value)
        self.ready()
    def login(self, username, password):
        self.fill('Username', username)
        self.fill('Password', password)
        self.click('Sign in')
    def nav(self, name):
        self.page.locator(f'[data-page={name}]').click()
        self.ready()
    def add_product(self, name):
        self.click(f'Add {name} to cart')
    def add_task(self, title, description='', priority='normal'):
        self.fill('Task title', title)
        self.fill('Description', description)
        self.select('Priority', priority)
        self.click('Add task')
    def titles(self, kind):
        return self.page.locator(f'[data-{kind}] h3').all_text_contents()
    def heading(self, text):
        expect(self.page.get_by_role('heading', name=text, exact=True)).to_be_visible()
    def error(self, text):
        expect(self.page.get_by_role('alert')).to_contain_text(text)
    def badge(self, n):
        expect(self.page.locator('#cart-count')).to_have_text(str(n))
    def text(self, text):
        expect(self.page.get_by_text(text, exact=True)).to_be_visible()
    def checkout(self, customer='Test Customer', postal='6000'):
        self.fill('Customer name', customer)
        self.fill('Postal code', postal)
        self.click('Place order')
