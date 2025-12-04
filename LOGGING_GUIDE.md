# Logging Guide - LyncSpace App

Comprehensive logging has been added to track all access control decisions, redirects, form submissions, and website page rendering.

## 📋 What's Being Logged

### 1. **Website Pages Rendering**
Tracks when pages are accessed and what content is loaded:
- **Homepage (`index.py`)**: User access, carousel slides, hero text, features, tech logos
- **About Page (`about.py`)**: Technology skills and logos loading
- **Careers Page (`careers.py`)**: Job openings and titles

**Log Examples:**
```
[INDEX PAGE] Rendering homepage for user: Guest
[INDEX PAGE] Loaded 5 carousel slides
[INDEX PAGE] Loaded hero section text
[INDEX PAGE] Loaded 6 features
[INDEX PAGE] Loaded 8 technology logos
[INDEX PAGE] ✓ Homepage context ready for user: Guest

[ABOUT PAGE] Rendering about page for user: Administrator
[ABOUT PAGE] Loaded 10 technology skills
[ABOUT PAGE] Loaded 8 technology logos
[ABOUT PAGE] ✓ About context ready for user: Administrator

[CAREERS PAGE] Rendering careers page for user: Guest
[CAREERS PAGE] Loaded 3 job openings
[CAREERS PAGE] Job titles: Senior Developer, UI/UX Designer, Project Manager
[CAREERS PAGE] ✓ Careers context ready for user: Guest
[CAREERS PAGE] No job openings found  // Warning when no jobs
```

### 2. **Access Control (`block_desk_access`)**
Tracks every user request and access decision:
- ✅ Administrator full access
- ✅ System User access to all routes
- ✅ Website User (Member) access control
- ❌ Guest blocks (login, logout, /app)
- ❌ Website User redirects

**Log Examples:**
```
[ACCESS CONTROL] Logged-in user: Administrator, Type: System User, Roles: ['Administrator'], Path: /
[ACCESS CONTROL] ✓ Administrator 'Administrator' allowed full access to: /
[ACCESS CONTROL] ✗ Guest blocked from /app → redirect to /
```

### 2. **Route Auto-Correction (`autocorrect_routes`)**
Tracks URL corrections and fuzzy matching:
- `/home` → `/index` redirects
- Fuzzy match redirects (typos)
- Invalid routes with no match

**Log Examples:**
```
[AUTOCORRECT] Redirecting /home → /index
[AUTOCORRECT] Fuzzy match redirect: /abut → /about
[AUTOCORRECT] Invalid route with no fuzzy match: /nonexistent
```

### 3. **Contact Form (`submit_contact`)**
Tracks all form submission attempts:
- Submission attempts (name + email)
- Validation failures
- Duplicate lead detection
- Successful lead creation
- Errors during save

**Log Examples:**
```
[CONTACT FORM] Submission attempt - Name: John Doe, Email: john@example.com
[CONTACT FORM] Validation failed - Errors: {'phone': 'Phone number must be exactly 10 digits'}
[CONTACT FORM] Duplicate lead found - Lead ID: LEAD-2024-00001
[CONTACT FORM] ✓ Success - Lead created: LEAD-2024-00002, Email: john@example.com
[CONTACT FORM] ✗ Error creating lead - Email: john@example.com, Error: Database connection failed
```

---

## 📂 Where to Find Logs

### Option 1: **Frappe Site Logs Directory**
```bash
# Navigate to your site's logs directory
cd ~/frappe-bench/sites/your-site-name/logs/

# View the latest log file
tail -f web.log

# Or search for specific log entries
grep "\[ACCESS CONTROL\]" web.log
grep "\[CONTACT FORM\]" web.log
grep "\[AUTOCORRECT\]" web.log
```

### Option 2: **Frappe Bench Logs**
```bash
# View live logs from bench
cd ~/frappe-bench
bench --site your-site-name console

# Or follow the error log
tail -f logs/bench.log
```

### Option 3: **Frappe Error Log DocType**
1. Login to Frappe Desk as Administrator
2. Go to: **Error Log** (search in awesome bar)
3. Filter by:
   - Method: `lyncspace_app.api.block_desk_access`
   - Method: `lyncspace_app.api.submit_contact`

---

## 🔍 How to Use the Logs

### Debug Access Control Issues
```bash
# Filter for access control decisions
grep "\[ACCESS CONTROL\]" ~/frappe-bench/sites/your-site/logs/web.log | tail -20

# Check Administrator access
grep "Administrator.*allowed full access" web.log

# Check Guest blocks
grep "Guest.*blocked" web.log
```

### Monitor Contact Form Submissions
```bash
# See all contact form activity
grep "\[CONTACT FORM\]" web.log | tail -20

# Check successful submissions only
grep "CONTACT FORM.*Success" web.log

# Check validation errors
grep "CONTACT FORM.*Validation failed" web.log
```

### Track Route Redirects
```bash
# See all autocorrect redirects
grep "\[AUTOCORRECT\]" web.log

# Check fuzzy matches
grep "Fuzzy match redirect" web.log
```

### Monitor Website Page Rendering
```bash
# See all page renders
grep -E "\[INDEX PAGE\]|\[ABOUT PAGE\]|\[CAREERS PAGE\]" web.log | tail -30

# Track homepage visits
grep "\[INDEX PAGE\] Rendering homepage" web.log

# Check what content is loading on homepage
grep "\[INDEX PAGE\] Loaded" web.log

# See careers page activity
grep "\[CAREERS PAGE\]" web.log

# Find pages with missing content
grep "No.*found\|not found" web.log | grep -E "INDEX|ABOUT|CAREERS"

# Track which users are accessing which pages
grep "Rendering.*for user" web.log | tail -20
```

---

## 🎯 Log Levels

The logging uses different levels:

- **DEBUG**: Verbose information (every request) - disabled by default in production
- **INFO**: Normal operations (successful actions, allowed access)
- **WARNING**: Important events (validation failures, blocked access)
- **ERROR**: Errors that need attention (database errors, exceptions)

### Enable DEBUG Logging

To see DEBUG level logs (more verbose):

**Edit site_config.json:**
```bash
cd ~/frappe-bench/sites/your-site
nano site_config.json
```

**Add:**
```json
{
  "logging": 2,
  "log_level": "DEBUG"
}
```

**Restart bench:**
```bash
bench restart
```

---

## 📊 Common Use Cases

### 1. **Debugging Redirect Issues**
```bash
# Track a specific user's journey
grep "user@example.com" web.log | grep -E "\[ACCESS CONTROL\]|\[AUTOCORRECT\]"
```

### 2. **Monitor Security Events**
```bash
# See all blocked access attempts
grep "✗" web.log | grep "\[ACCESS CONTROL\]"
```

### 3. **Track Form Submissions**
```bash
# See conversion rate (attempts vs success)
echo "Attempts: $(grep 'Submission attempt' web.log | wc -l)"
echo "Success: $(grep 'Success - Lead created' web.log | wc -l)"
```

### 4. **Find Typos in URLs**
```bash
# See what URLs users are mistyping
grep "Fuzzy match redirect" web.log
```

### 5. **Track Page Popularity**
```bash
# Count page visits
echo "Homepage views: $(grep '\[INDEX PAGE\] Rendering homepage' web.log | wc -l)"
echo "About page views: $(grep '\[ABOUT PAGE\] Rendering about' web.log | wc -l)"
echo "Careers page views: $(grep '\[CAREERS PAGE\] Rendering careers' web.log | wc -l)"
```

### 6. **Debug Missing Content**
```bash
# Check if content is loading properly
grep "\[INDEX PAGE\] No.*found\|warning" web.log
grep "\[CAREERS PAGE\] No job openings" web.log
```

### 7. **User Journey Tracking**
```bash
# See what pages a specific user visited
grep "Guest" web.log | grep -E "INDEX PAGE|ABOUT PAGE|CAREERS PAGE" | grep "Rendering"
```

---

## 🔧 Troubleshooting

### Logs Not Appearing?

1. **Check if hooks are registered:**
   ```bash
   bench --site your-site console
   ```
   ```python
   import frappe
   from lyncspace_app import hooks
   print(hooks.before_request)
   # Should show: ['lyncspace_app.api.block_desk_access', 'lyncspace_app.api.autocorrect_routes']
   ```

2. **Clear cache and restart:**
   ```bash
   bench clear-cache
   bench clear-website-cache
   bench restart
   ```

3. **Check file permissions:**
   ```bash
   ls -la ~/frappe-bench/sites/your-site/logs/
   ```

### Too Many Logs?

To reduce log verbosity, remove the DEBUG line (line 203 in api.py):
```python
# Comment this out to reduce noise:
# frappe.logger().debug(f"[ACCESS CONTROL] Path: {path}, User: {user}")
```

---

## 🎨 Log Format

All logs follow this format:
```
[CATEGORY] Message - Details
```

Where:
- `[INDEX PAGE]` - Homepage rendering
- `[ABOUT PAGE]` - About page rendering
- `[CAREERS PAGE]` - Careers page rendering
- `[ACCESS CONTROL]` - Access control decisions
- `[AUTOCORRECT]` - Route corrections
- `[CONTACT FORM]` - Form submissions
- `✓` - Success indicator
- `✗` - Blocked/error indicator

---

## 📈 Log Analysis Tools

### Quick Stats Script

Create `analyze_logs.sh`:
```bash
#!/bin/bash
LOG_FILE="$HOME/frappe-bench/sites/your-site/logs/web.log"

echo "=== Access Control Stats ==="
echo "Administrator accesses: $(grep 'Administrator.*allowed' $LOG_FILE | wc -l)"
echo "Guest blocks: $(grep 'Guest.*blocked' $LOG_FILE | wc -l)"
echo

echo "=== Website Page Stats ==="
echo "Homepage views: $(grep '\[INDEX PAGE\] Rendering homepage' $LOG_FILE | wc -l)"
echo "About page views: $(grep '\[ABOUT PAGE\] Rendering about' $LOG_FILE | wc -l)"
echo "Careers page views: $(grep '\[CAREERS PAGE\] Rendering careers' $LOG_FILE | wc -l)"
echo "Content warnings: $(grep -E 'INDEX PAGE|ABOUT PAGE|CAREERS PAGE' $LOG_FILE | grep -i 'warning\|not found' | wc -l)"
echo

echo "=== Contact Form Stats ==="
echo "Total attempts: $(grep 'Submission attempt' $LOG_FILE | wc -l)"
echo "Successful: $(grep 'Success - Lead created' $LOG_FILE | wc -l)"
echo "Validation errors: $(grep 'Validation failed' $LOG_FILE | wc -l)"
echo "Duplicates: $(grep 'Duplicate lead' $LOG_FILE | wc -l)"
echo

echo "=== Route Stats ==="
echo "Auto-corrections: $(grep '\[AUTOCORRECT\]' $LOG_FILE | wc -l)"
echo "Fuzzy matches: $(grep 'Fuzzy match' $LOG_FILE | wc -l)"
```

Make executable and run:
```bash
chmod +x analyze_logs.sh
./analyze_logs.sh
```

---

## 🔐 Security Note

Logs may contain sensitive information (email addresses, usernames). Ensure:
- Log files have proper permissions (600 or 640)
- Logs are rotated regularly
- Sensitive data is not logged in production

**To disable email logging in production:**

Edit line 23 in `api.py`:
```python
# Before:
frappe.logger().info(f"[CONTACT FORM] Submission attempt - Name: {lead_name}, Email: {email_id}")

# After:
frappe.logger().info(f"[CONTACT FORM] Submission attempt")
```

---

## 📞 Support

If logs show unexpected behavior:
1. Copy relevant log entries
2. Check the timestamp
3. Note the user and path
4. Create an issue with log context

Example issue report:
```
Issue: Administrator being redirected from /index

Log evidence:
[2024-12-04 10:30:15] [ACCESS CONTROL] Administrator 'Administrator' allowed full access to: /index
[2024-12-04 10:30:15] [AUTOCORRECT] Redirecting /index → /home

Expected: No redirect
Actual: Redirect happening
```
