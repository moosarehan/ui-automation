from behave import given, when, then
from playwright.sync_api import expect
from framework import data


@given("the shop is open")
def open_shop(context):
    context.page.goto(context.base_url)


@when('I sign in with Excel account "{key}"')
def sign_in(context, key):
    account = data.excel(key)
    context.login.submit(account["username"] or "", account["password"] or "")


@given("I am a signed-in student")
def signed_in(context):
    open_shop(context)
    sign_in(context, "valid")
    expect(context.page.get_by_role("heading", name="Supply catalog")).to_be_visible()


@then('the status reads "{message}"')
def status(context, message):
    expect(context.page.get_by_role("status")).to_have_text(message)


@when('I search using database case "{key}"')
def search(context, key):
    context.case = data.database(key)
    context.catalog.search(context.case["term"])


@then("the catalog matches the stored result")
def results(context):
    expected = context.case["expected"]
    if expected:
        expect(context.catalog.items).to_have_text([expected])
    else:
        expect(context.catalog.items).to_have_count(0)
        expect(context.page.get_by_text("No supplies match your search.")).to_be_visible()


@when('I reserve the Redis order "{key}"')
def reserve(context, key):
    context.order = data.reservation(key)
    context.catalog.reserve(**context.order)


@then("the reservation identifies the product and student")
def confirmation(context):
    status(context, "Reserved {product} for {student}".format(**context.order))


@then('the catalog is "{state}"')
def catalog_state(context, state):
    heading = context.page.get_by_role("heading", name="Supply catalog")
    if state == "open":
        expect(heading).to_be_visible()
    elif state == "closed":
        expect(heading).to_be_hidden()
    else:
        raise ValueError(f"Unknown catalog state: {state}")


@then('the sign-in "{field}" is marked as required and empty')
def login_field_required(context, field):
    expect(context.page.locator("input:required:invalid").and_(context.page.get_by_label(field))).to_be_visible()


@when("I clear the product search")
def clear_search(context):
    context.catalog.search("")


@then("all three supplies are visible")
def full_catalog(context):
    expect(context.catalog.items).to_have_text(["Lab notebook", "Graph paper", "Drawing pencil"])


@when("I try to reserve a supply without a pickup name")
def reserve_without_name(context):
    context.catalog.reserve("Lab notebook", "")


@then("the pickup name is marked as required and empty")
def pickup_name_required(context):
    invalid = context.page.locator("input:required:invalid")
    expect(invalid.and_(context.page.get_by_label("Pickup name"))).to_be_visible()


@when('I reserve "{product}" for "{student}"')
def reserve_product(context, product, student):
    context.catalog.reserve(product, student)
