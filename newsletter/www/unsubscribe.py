import hmac

import frappe
from frappe.utils.verified_command import get_signed_params

from newsletter.newsletter.doctype.newsletter.newsletter import confirmed_unsubscribe

no_cache = True


def get_context(context):
	if not is_signed_link():
		context.status = "invalid"
		return

	email = frappe.request.args.get("email")
	groups = frappe.get_all(
		"Email Group Member", filters={"email": email, "unsubscribed": 0}, pluck="email_group"
	)

	if frappe.request.method == "POST":
		for group in groups:
			confirmed_unsubscribe(email, group)
		frappe.db.commit()
		frappe.local.flags.redirect_location = frappe.request.full_path
		raise frappe.Redirect

	context.email = email
	context.status = "subscribed" if groups else "unsubscribed"


def is_signed_link():
	query_string = frappe.safe_decode(frappe.request.query_string)
	params, separator, _signature = query_string.partition("&_signature=")
	return (
		bool(separator)
		and bool(frappe.request.args.get("email"))
		and hmac.compare_digest(get_signed_params(params), query_string)
	)
