# مخطط المعمارية

```text
العميل / Swagger UI
        |
        v
FastAPI Routers
        |
        v
Service Layer
        |
        v
SQLAlchemy Models
        |
        v
SQLite Database
```

الترتيب: يستدعي العميل نقطة نهاية Router، وينفذ Router التحقق والصلاحيات، وينفذ Service منطق الأعمال، ثم يستخدم Model قاعدة البيانات، ويعاد النتيجة عبر Router إلى العميل.
