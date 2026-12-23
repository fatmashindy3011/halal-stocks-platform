"""Web & REST API layer (Flask): handles HTTP requests and rendering; business logic lives in services.py."""
import io
import os

from flask import (Flask, Response, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from matplotlib.figure import Figure  # Use Figure directly (not pyplot) for thread safety across requests

from database import Database
from exceptions import (AppError, AuthError, DatabaseError, InvalidInputError,
                        MarketDataError, StockNotFoundError)
from models import clean_symbol, fetch_history
from services import TradingService

STATUS_COLORS = {
    "light": {"halal": "#059669", "haram": "#dc2626", "doubtful": "#d97706"},
    "dark":  {"halal": "#10b981", "haram": "#f43f5e", "doubtful": "#eab308"},
}

CHART_THEMES = {
    "light": {
        "bg": "#ffffff",
        "grid": "#e2ebe6",
        "spine": "#d6e3dc",
        "text": "#475569",
        "title": "#0f2922",
    },
    "dark": {
        "bg": "#0e201b",
        "grid": "#1c362e",
        "spine": "#213f36",
        "text": "#94b0a7",
        "title": "#ecfdf5",
    },
}


def build_chart(symbol, status, theme="light", history_fetcher=fetch_history):
    """Renders a theme-aware price chart with matplotlib and returns PNG bytes."""
    times, prices = history_fetcher(symbol)
    t_key = "dark" if theme == "dark" else "light"
    palette = CHART_THEMES[t_key]
    color = STATUS_COLORS[t_key].get(status, STATUS_COLORS[t_key]["doubtful"])
    x = list(range(len(prices)))

    fig = Figure(figsize=(8.6, 3.5), facecolor=palette["bg"])
    ax = fig.add_subplot(111, facecolor=palette["bg"])

    ax.plot(x, prices, color=color, linewidth=2.2, solid_capstyle="round")
    y_min, y_max = min(prices), max(prices)
    pad = (y_max - y_min) * 0.12 if y_max > y_min else max(y_max * 0.02, 1.0)
    ax.set_ylim(y_min - pad, y_max + pad)
    ax.fill_between(x, prices, y_min - pad, color=color, alpha=0.14)

    # Subtle reference average line
    avg_price = sum(prices) / len(prices)
    ax.axhline(avg_price, color=palette["text"], linestyle="--", linewidth=0.9, alpha=0.35)

    # Latest price marker dot
    ax.scatter([x[-1]], [prices[-1]], color=color, s=36, zorder=5,
               edgecolors=palette["bg"], linewidths=1.5)

    ticks = x[::max(1, len(x) // 5)]
    ax.set_xticks(ticks)
    ax.set_xticklabels(
        [times[i].strftime("%d/%m %H:%M") if hasattr(times[i], "strftime") else str(times[i])
         for i in ticks],
        color=palette["text"], fontsize=8.5,
    )
    ax.tick_params(axis="y", colors=palette["text"], labelsize=8.5)
    ax.grid(axis="y", color=palette["grid"], linestyle="-", linewidth=0.8, alpha=0.8)
    ax.grid(axis="x", visible=False)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(palette["spine"])
    ax.spines["bottom"].set_color(palette["spine"])

    change = prices[-1] - prices[0]
    pct = (change / prices[0] * 100) if prices[0] else 0.0
    sign = "+" if change >= 0 else ""
    ax.set_title(
        f"{symbol}   {prices[-1]:,.2f}   ({sign}{pct:.2f}%)",
        color=palette["title"], fontsize=11, fontweight="bold", loc="left", pad=10,
    )
    fig.tight_layout()

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=120, facecolor=fig.get_facecolor())
    return buffer.getvalue()


def _error_status_code(error):
    if isinstance(error, InvalidInputError):
        return 400
    if isinstance(error, AuthError):
        return 401
    if isinstance(error, StockNotFoundError):
        return 404
    if isinstance(error, MarketDataError):
        return 502
    if isinstance(error, DatabaseError):
        return 503
    return 400


def create_app(service=None, history_fetcher=fetch_history):
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-me")
    service = service or TradingService(Database())

    def current_user():
        try:
            user_id = session.get("user_id")
            return service.get_user(user_id) if user_id else None
        except AppError:
            return None

    def logged_in_id():
        if not session.get("user_id"):
            raise AuthError("سجّل دخولك الأول")
        return session["user_id"]

    @app.context_processor
    def inject_globals():
        db_backend = getattr(service.db, "backend", "db")
        try:
            stats = service.db.get_company_stats()
        except Exception:
            stats = {"total": 0, "halal": 0, "haram": 0, "doubtful": 0, "markets": 0}
        return {
            "user": current_user(),
            "db_backend": db_backend,
            "directory_stats": stats,
        }

    @app.errorhandler(AppError)
    def handle_app_error(error):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": str(error), "type": type(error).__name__}), _error_status_code(error)
        flash(str(error), "error")
        return redirect(request.referrer or url_for("index"))

    # ==========================================================
    # Web Pages
    # ==========================================================
    @app.route("/")
    def index():
        symbol = request.args.get("symbol", "").strip()
        asset = status = reasons = metrics = company_profile = None
        owned = 0.0
        if symbol:
            try:
                asset, status, reasons = service.analyze(symbol)
                metrics = asset.get_metrics()
                company_profile = service.get_company(asset.symbol)
                user = current_user()
                if user:
                    owned = service.owned_quantity(user.id, asset.symbol)
            except AppError as error:
                flash(str(error), "error")

        overview = service.company_overview()
        featured = service.list_companies(limit=12)
        return render_template(
            "index.html",
            symbol=symbol,
            asset=asset,
            status=status,
            reasons=reasons,
            metrics=metrics,
            company_profile=company_profile,
            owned=owned,
            featured_companies=featured,
            sectors=overview["sectors"],
            markets=overview["markets"],
        )

    @app.route("/companies")
    def companies_page():
        q = request.args.get("q", "").strip()
        sector = request.args.get("sector", "").strip()
        status_filter = request.args.get("status", "").strip()
        market = request.args.get("market", "").strip()

        companies = service.list_companies(
            query=q, sector=sector, status=status_filter, market=market, limit=200
        )
        overview = service.company_overview()
        return render_template(
            "companies.html",
            companies=companies,
            q=q,
            sector=sector,
            status_filter=status_filter,
            market=market,
            sectors=overview["sectors"],
            markets=overview["markets"],
            stats=overview["stats"],
        )

    @app.route("/chart/<symbol>.png")
    def chart(symbol):
        status = request.args.get("status", "doubtful")
        theme = request.args.get("theme", "light")
        try:
            png = build_chart(clean_symbol(symbol), status, theme=theme, history_fetcher=history_fetcher)
        except AppError as error:
            return Response(str(error), status=404)
        return Response(png, mimetype="image/png", headers={"Cache-Control": "no-store"})

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = service.login(request.form.get("username"), request.form.get("password"))
            session["user_id"] = user.id
            flash(f"أهلاً بيك يا {user.username}!", "success")
            return redirect(url_for("index"))
        return render_template("auth.html")

    @app.post("/register")
    def register():
        user = service.register(request.form.get("username"), request.form.get("password"))
        session["user_id"] = user.id
        flash("تم إنشاء حسابك بنجاح برصيد تجريبي 10,000$", "success")
        return redirect(url_for("index"))

    @app.route("/logout")
    def logout():
        session.clear()
        flash("تم تسجيل الخروج بنجاح", "success")
        return redirect(url_for("index"))

    @app.post("/buy")
    def buy():
        asset = service.buy(logged_in_id(), request.form.get("symbol"), request.form.get("quantity"))
        flash(f"تم شراء {request.form.get('quantity')} من {asset.symbol} بنجاح", "success")
        return redirect(request.referrer or url_for("index", symbol=asset.symbol))

    @app.post("/sell")
    def sell():
        asset = service.sell(logged_in_id(), request.form.get("symbol"), request.form.get("quantity"))
        flash(f"تم بيع {request.form.get('quantity')} من {asset.symbol} بنجاح", "success")
        return redirect(request.referrer or url_for("index", symbol=asset.symbol))

    @app.route("/portfolio")
    def portfolio():
        if not session.get("user_id"):
            return redirect(url_for("login"))
        positions, transactions = service.portfolio(session["user_id"])
        # Enrich each portfolio holding with its company directory profile if available
        enriched_positions = []
        for p in positions:
            comp = service.get_company(p["asset_symbol"])
            enriched_positions.append({**p, "company": comp})
        total_trades_volume = sum(t["quantity"] * t["price"] for t in transactions)
        return render_template(
            "portfolio.html",
            positions=enriched_positions,
            transactions=transactions,
            total_trades_volume=total_trades_volume,
        )

    # ==========================================================
    # REST JSON API Endpoints
    # ==========================================================
    @app.get("/api/health")
    def api_health():
        stats = service.db.get_company_stats()
        return jsonify({
            "ok": True,
            "service": "halal-stocks-platform",
            "db_backend": getattr(service.db, "backend", "unknown"),
            "db_note": getattr(service.db, "connection_note", ""),
            "companies_count": stats["total"],
            "stats": stats,
        })

    @app.get("/api/companies")
    def api_companies():
        q = request.args.get("q", "").strip()
        sector = request.args.get("sector", "").strip()
        status_filter = request.args.get("status", "").strip()
        market = request.args.get("market", "").strip()
        try:
            limit = min(max(int(request.args.get("limit", 100)), 1), 200)
        except ValueError:
            limit = 100

        items = service.list_companies(
            query=q, sector=sector, status=status_filter, market=market, limit=limit
        )
        overview = service.company_overview()
        return jsonify({
            "ok": True,
            "count": len(items),
            "stats": overview["stats"],
            "sectors": overview["sectors"],
            "markets": overview["markets"],
            "companies": items,
        })

    @app.get("/api/analyze/<symbol>")
    def api_analyze(symbol):
        asset, status, reasons = service.analyze(symbol)
        company_profile = service.get_company(asset.symbol)
        return jsonify({
            "ok": True,
            "symbol": asset.symbol,
            "name": asset.name,
            "asset_type": asset.asset_type,
            "price": asset.price,
            "currency": getattr(asset, "currency", "USD"),
            "sector": getattr(asset, "sector", ""),
            "industry": getattr(asset, "industry", ""),
            "status": status,
            "reasons": reasons,
            "metrics": asset.get_metrics(),
            "company_profile": company_profile,
        })

    @app.get("/api/history/<symbol>")
    def api_history(symbol):
        cleaned = clean_symbol(symbol)
        times, prices = history_fetcher(cleaned)
        change = prices[-1] - prices[0]
        change_pct = (change / prices[0] * 100) if prices[0] else 0.0
        return jsonify({
            "ok": True,
            "symbol": cleaned,
            "points": len(prices),
            "open": round(prices[0], 4),
            "latest": round(prices[-1], 4),
            "high": round(max(prices), 4),
            "low": round(min(prices), 4),
            "change": round(change, 4),
            "change_pct": round(change_pct, 2),
            "times": [t.isoformat() if hasattr(t, "isoformat") else str(t) for t in times],
            "prices": [round(p, 4) for p in prices],
        })

    return app


if __name__ == "__main__":
    db = Database()
    if db.connection_note:
        print("[DB]", db.connection_note)
    create_app(TradingService(db)).run(debug=True)
