import frappe

def get_context(context):
    # LOG: Careers page rendering
    user = frappe.session.user
    frappe.logger().info(f"[CAREERS PAGE] Rendering careers page for user: {user}")

    context.no_cache = 1  # optional, so changes show immediately

    context.jobs = frappe.get_all(
        "Job Opening",
        filters={"published": 1},
        fields=[
            "name",
            "job_title",
            "intro",
            "requirements",
            "sort_order",
        ],
        order_by="sort_order asc",
        ignore_permissions=True,  # 🔥 important for public website
    )

    if context.jobs:
        frappe.logger().info(f"[CAREERS PAGE] Loaded {len(context.jobs)} job openings")
        # Log job titles for debugging
        job_titles = [job.get('job_title') for job in context.jobs]
        frappe.logger().info(f"[CAREERS PAGE] Job titles: {', '.join(job_titles)}")
    else:
        frappe.logger().warning("[CAREERS PAGE] No job openings found")

    frappe.logger().info(f"[CAREERS PAGE] ✓ Careers context ready for user: {user}")
    return context
