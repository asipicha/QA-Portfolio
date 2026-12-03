"""40 browser scenarios; isolated database and browser context per case."""
import pytest
from playwright.sync_api import expect
from tests.python.pages import Workspace


def test_ui01_valid_login(page, credentials):
    w = Workspace(page)
    w.login(**credentials)
    w.heading('Product catalog')
    assert len(w.titles('product')) == 5


def test_ui02_wrong_password(page, credentials):
    w = Workspace(page)
    w.login(credentials['username'], 'incorrect')
    w.error('Invalid credentials')
    w.heading('Sign in')


def test_ui03_empty_username(page):
    w = Workspace(page)
    w.login('', 'practice-password-123')
    w.error('username must contain')


def test_ui04_empty_password(page, credentials):
    w = Workspace(page)
    w.login(credentials['username'], '')
    w.error('password must contain')


def test_ui05_logout(signed):
    signed.click('Sign out')
    signed.heading('Sign in')
    expect(signed.page.locator('#nav')).to_be_hidden()


def test_ui06_session_refresh(signed):
    signed.page.reload()
    signed.ready()
    signed.heading('Product catalog')


def test_ui07_logout_refresh(signed):
    signed.click('Sign out')
    signed.page.reload()
    signed.ready()
    signed.heading('Sign in')


@pytest.mark.parametrize('sort,reverse', [('name', False), ('name_desc', True)], ids=['UI08-name-ascending', 'UI09-name-descending'])


def test_name_sort(signed, sort, reverse):
    signed.select('Sort products', sort)
    names = signed.titles('product')
    assert len(names) == 5 and names == sorted(names, reverse=reverse)


@pytest.mark.parametrize('sort,reverse', [('price', False), ('price_desc', True)], ids=['UI10-price-ascending', 'UI11-price-descending'])


def test_price_sort(signed, sort, reverse):
    signed.select('Sort products', sort)
    prices = [int(round(float(x[1:])*100)) for x in signed.page.get_by_test_id('price').all_text_contents()]
    assert len(prices) == 5 and prices == sorted(prices, reverse=reverse)


def test_ui12_search_match(signed):
    signed.fill('Search products', 'mug')
    signed.click('Search')
    assert signed.titles('product') == ['Travel Mug']


def test_ui13_search_no_match(signed):
    signed.fill('Search products', 'impossible')
    signed.click('Search')
    signed.text('No products found')


def test_ui14_search_case_insensitive(signed):
    signed.fill('Search products', 'NOTEBOOK')
    signed.click('Search')
    assert signed.titles('product') == ['Notebook']


def test_ui15_cart_initial(signed):
    signed.nav('cart')
    signed.text('Your cart is empty')
    signed.text('Total: $0.00')
    signed.badge(0)


def test_ui16_add_product(signed):
    signed.add_product('Notebook')
    signed.badge(1)
    signed.nav('cart')
    assert signed.titles('cart') == ['Notebook']
    signed.text('Total: $5.99')


def test_ui17_repeat_add(signed):
    signed.add_product('Notebook')
    signed.add_product('Notebook')
    signed.badge(2)
    signed.nav('cart')
    expect(signed.page.get_by_label('Quantity for Notebook')).to_have_value('2')
    signed.text('Total: $11.98')


def test_ui18_multiple_products(signed):
    signed.add_product('Notebook')
    signed.add_product('Desk Lamp')
    signed.nav('cart')
    assert signed.titles('cart') == ['Desk Lamp', 'Notebook']
    signed.badge(2)
    signed.text('Total: $30.98')


def test_ui19_update_quantity(signed):
    signed.add_product('Notebook')
    signed.nav('cart')
    signed.fill('Quantity for Notebook', '3')
    signed.click('Update Notebook')
    signed.badge(3)
    signed.text('Total: $17.97')


def test_ui20_invalid_quantity(signed):
    signed.add_product('Notebook')
    signed.nav('cart')
    signed.fill('Quantity for Notebook', '0')
    signed.click('Update Notebook')
    signed.error('Quantity must be 1-10')
    signed.badge(1)


def test_ui21_remove_item(signed):
    signed.add_product('Notebook')
    signed.nav('cart')
    signed.click('Remove Notebook')
    signed.text('Your cart is empty')
    signed.badge(0)


def test_ui22_cart_persistence(signed):
    signed.add_product('Notebook')
    signed.page.reload()
    signed.ready()
    signed.nav('cart')
    assert signed.titles('cart') == ['Notebook']
    signed.badge(1)


def checkout_start(w):
    w.add_product('Notebook')
    w.nav('cart')
    w.click('Checkout')


def test_ui23_checkout_success(signed):
    checkout_start(signed)
    signed.checkout()
    signed.heading('Order confirmed')
    signed.text('Paid $5.99')
    signed.badge(0)


def test_ui24_checkout_missing_customer(signed):
    checkout_start(signed)
    signed.checkout(customer='')
    signed.error('customer must contain')
    signed.heading('Checkout')


def test_ui25_checkout_invalid_postal(signed):
    checkout_start(signed)
    signed.checkout(postal='!')
    signed.error('postal_code must contain')
    signed.badge(1)


def test_ui26_checkout_cancel(signed):
    checkout_start(signed)
    signed.click('Cancel')
    signed.heading('Shopping cart')
    signed.badge(1)


def test_ui27_order_history(signed):
    checkout_start(signed)
    signed.checkout()
    signed.nav('orders')
    signed.heading('Order history')
    assert len(signed.titles('order')) == 1
    signed.text('$5.99')


def test_ui28_empty_order_history(signed):
    signed.nav('orders')
    signed.text('No orders yet')


def test_ui29_empty_task_board(signed):
    signed.nav('tasks')
    signed.text('No tasks found')


def test_ui30_create_task(signed):
    signed.nav('tasks')
    signed.add_task('Review release', 'Check logs', 'high')
    assert signed.titles('task') == ['Review release']
    signed.text('Check logs')
    signed.text('Priority: high')


def test_ui31_whitespace_task(signed):
    signed.nav('tasks')
    signed.add_task('   ')
    signed.error('title must contain')
    assert signed.titles('task') == []


def test_ui32_trim_task(signed):
    signed.nav('tasks')
    signed.add_task('  Review release  ')
    assert signed.titles('task') == ['Review release']


def test_ui33_complete_task(signed):
    signed.nav('tasks')
    signed.add_task('Review')
    signed.click('Complete Review')
    signed.text('Status: done')


def test_ui34_reopen_task(signed):
    signed.nav('tasks')
    signed.add_task('Review')
    signed.click('Complete Review')
    signed.click('Reopen Review')
    signed.text('Status: open')


def test_ui35_filter_open(signed):
    signed.nav('tasks')
    signed.add_task('Done')
    signed.add_task('Open')
    signed.click('Complete Done')
    signed.select('Filter tasks', 'open')
    assert signed.titles('task') == ['Open']


def test_ui36_filter_done(signed):
    signed.nav('tasks')
    signed.add_task('Done')
    signed.add_task('Open')
    signed.click('Complete Done')
    signed.select('Filter tasks', 'done')
    assert signed.titles('task') == ['Done']


def test_ui37_edit_task(signed):
    signed.nav('tasks')
    signed.add_task('Old')
    signed.click('Edit Old')
    signed.fill('Task title', 'New')
    signed.click('Save task')
    assert signed.titles('task') == ['New']


def test_ui38_cancel_edit(signed):
    signed.nav('tasks')
    signed.add_task('Old')
    signed.click('Edit Old')
    signed.fill('Task title', 'New')
    signed.click('Cancel')
    assert signed.titles('task') == ['Old']


def test_ui39_delete_only_target(signed):
    signed.nav('tasks')
    signed.add_task('Keep')
    signed.add_task('Remove')
    signed.click('Delete Remove')
    assert signed.titles('task') == ['Keep']


def test_ui40_task_persistence(signed):
    signed.nav('tasks')
    signed.add_task('Persist')
    signed.click('Complete Persist')
    signed.page.reload()
    signed.ready()
    signed.nav('tasks')
    assert signed.titles('task') == ['Persist']
    signed.text('Status: done')
