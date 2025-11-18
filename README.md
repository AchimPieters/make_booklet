# make_booklet

Convert any PDF into a **print-ready booklet** with automatic page trimming for proper cutting on crop marks.

✂️ **Odd pages trim left** (inner edge)  
✂️ **Even pages trim right** (inner edge)  
📄 Pages are **auto-padded** to a multiple of 4  
📚 Output is imposed as booklet spreads

---

## 🚀 Features
- No external PDF tools required (pure `pypdf`)
- Preserves outer crop lines and top/bottom margins
- Works with TrimBox / ArtBox if defined
- Opens correctly in Adobe Acrobat & browsers

---

## 📦 Install

```bash
pip install pypdf
