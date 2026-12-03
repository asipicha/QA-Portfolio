"""Ten focused accessibility checks. Not a complete WCAG conformance audit."""
from playwright.sync_api import expect
from tests.python.pages import Workspace


def test_a11y01_document_language(page):
    expect(page.locator('html')).to_have_attribute('lang', 'en')
    expect(page).to_have_title('QualityLab | Practice workspace')


def test_a11y02_main_landmark(page):
    expect(page.get_by_role('main')).to_have_count(1)
    expect(page.get_by_role('heading', level=1)).to_have_count(1)


def test_a11y03_form_label_associations(page):
    expect(page.get_by_label('Username', exact=True)).to_have_attribute('id', 'field-username')
    expect(page.get_by_label('Password', exact=True)).to_have_attribute('type', 'password')


def test_a11y04_keyboard_tab_order(page):
    page.keyboard.press('Tab')
    expect(page.get_by_role('link', name='Skip to content')).to_be_focused()
    page.keyboard.press('Tab')
    expect(page.get_by_label('Username')).to_be_focused()
    page.keyboard.press('Tab')
    expect(page.get_by_label('Password')).to_be_focused()
    page.keyboard.press('Tab')
    expect(page.get_by_role('button', name='Sign in')).to_be_focused()


def test_a11y05_skip_link(page):
    page.keyboard.press('Tab')
    page.keyboard.press('Enter')
    expect(page.get_by_role('main')).to_be_focused()


def test_a11y06_keyboard_sign_in(page, credentials):
    page.get_by_label('Username').fill(credentials['username'])
    page.get_by_label('Password').fill(credentials['password'])
    page.keyboard.press('Enter')
    Workspace(page).ready()
    expect(page.get_by_role('heading', name='Product catalog')).to_be_visible()


def test_a11y07_error_live_region(page):
    Workspace(page).login('', '')
    expect(page.get_by_role('alert')).to_be_visible()
    expect(page.get_by_role('alert')).to_contain_text('username')


def test_a11y08_status_live_region(signed):
    signed.add_product('Notebook')
    expect(signed.page.get_by_role('status')).to_have_text('Notebook added to cart')
    expect(signed.page.get_by_role('status')).to_have_attribute('aria-live', 'polite')


def test_a11y09_task_controls_named(signed):
    signed.nav('tasks')
    signed.add_task('Review')
    expect(signed.button('Complete Review')).to_be_visible()
    expect(signed.button('Edit Review')).to_be_visible()
    expect(signed.button('Delete Review')).to_be_visible()


def test_a11y10_mobile_reflow(signed):
    signed.page.set_viewport_size({'width':320, 'height':720})
    signed.nav('shop')
    assert signed.page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    expect(signed.button('Add Notebook to cart')).to_be_visible()
