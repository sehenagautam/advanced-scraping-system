# 🚀 Inquiry Nepal Scraper - Quick Reference

## ⚡ One-Liner Commands

### Get URLs (Browser Console - Mac)
Press `Cmd + Option + J` in Chrome, paste this:

```javascript
var scrollInterval=setInterval(()=>window.scrollTo(0,document.body.scrollHeight),2000);setTimeout(()=>{clearInterval(scrollInterval);var urls=[];document.querySelectorAll('a[href*="/listing/"]').forEach(link=>{if(link.href.includes('/listing/')&&!link.href.includes('/listing-category/')&&!urls.includes(link.href)){urls.push(link.href);}});navigator.clipboard.writeText(urls.join('\n'));alert('✅ Copied '+urls.length+' URLs!');},30000);
```

### Run Scraper
```bash
python3 inquirynepal_manual_scraper.py --urls-file business_urls.txt
```

### View Results
```bash
cat output/inquirynepal_manual.csv
```

---

## 📁 Files

```
brevo/
├── README.md                        📖 Full documentation
├── START_HERE_INQUIRY_NEPAL.md      🎓 Step-by-step guide
├── QUICK_REFERENCE.md               ⚡ This file
├── inquirynepal_manual_scraper.py   ⭐ Main scraper (use this)
├── inquirynepal_selenium_scraper.py 🤖 Automated option
├── requirements.txt                 📦 Dependencies
└── output/
    └── inquirynepal_manual.csv      ✅ Results
```

---

## 🎯 Quick Test

```bash
cd /Users/sehenagautam/Documents/brevo

echo "https://www.inquirynepal.com/listing/web-studio-nepal/" > test.txt
python3 inquirynepal_manual_scraper.py --urls-file test.txt
cat output/inquirynepal_manual.csv
```

---

## 📊 Output Format

```csv
Name,Email,Phone,Website,Keyword
Business Name,email@company.com,+977 1 234567,https://website.com,Category
```

---

## 🔑 Key Points

- ✅ Use **inquirynepal_manual_scraper.py** (most reliable)
- ✅ Collect URLs via browser console (fastest)
- ✅ Scraper finds emails from business websites automatically
- ✅ 60-70% email success rate
- ✅ ~2 seconds per business

---

## 📞 Popular Categories

```
IT Business:   /listing-category/it-business/
Hotels:        /listing-category/hotel/
Banks:         /listing-category/banks/
Hospitals:     /listing-category/hospital/
Restaurants:   /listing-category/restaurants/
Education:     /listing-category/colleges-universities/
```

Prefix with: `https://www.inquirynepal.com`

---

## 🆘 Mac Console Shortcuts

- **Chrome:** `Cmd + Option + J`
- **Safari:** `Cmd + Option + C`
- **Firefox:** `Cmd + Option + K`

---

**Full docs:** `README.md` | **Tutorial:** `START_HERE_INQUIRY_NEPAL.md`


