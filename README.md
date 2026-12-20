# MVidarr

**A comprehensive music video management and discovery platform** that helps you organize, discover, and stream your music video collection with intelligent artist management and advanced search capabilities.

![Artist Screen](mvidarr-screen.png)

## ✨ Key Features

- **🎯 Advanced Artist Management** - Multi-criteria search and bulk operations
- **🔍 Comprehensive Video Discovery** - Dual-source integration (MusicBrainz + YouTube)  
- **🖼️ Advanced Thumbnail Management** - Multi-source search and cropping
- **📁 Intelligent Organization** - Automatic folder creation and cleanup
- **🔎 Advanced Search System** - Real-time suggestions and filtering
- **⚡ Bulk Operations** - Multi-select editing and batch processing
- **📺 Video Streaming** - Built-in player with transcoding support
- **💚 System Health Monitoring** - Comprehensive diagnostics
- **⚙️ Database-Driven Settings** - Complete configuration management
- **📥 Download Management** - Queue visualization and progress tracking
- **🎨 Modern UI** - Left sidebar navigation with theme system
- **📺 MvTV Continuous Player** - Cinematic mode for uninterrupted viewing
- **🎭 Genre Management** - Automatic genre tagging and filtering
- **🔐 User Authentication** - Role-based access control with security features
- **🎨 Advanced Theme System** - 6 built-in themes with export/import functionality

## 🚀 **LATEST: v1.2.3 - Dependency Sweep**

**Released**: December 20, 2026

- **📦 Dependencies**: aiohttp 3.14.5, redis 8.2.1, marshmallow 4.4.0 (dev: pytest 9.2.0, imagehash 5.0.3). No CVEs; pip-audit clean.
- **📝 Behind a reverse proxy?** After rebuilding, make sure `TRUSTED_PROXY_HOSTS` is still set for your proxy. See [Troubleshooting](docs/TROUBLESHOOTING.md).

📜 **[View the full changelog](CHANGELOG.md)** for v1.2.3's complete notes and every earlier release.

## 🚀 Previous: v1.2.2 - MusicBrainz TLS Verification and Audit Fix

**Released**: December 13, 2026

- **🔒 Security**: MusicBrainz requests verify TLS certificates again (certificate checking had been switched off)
- **🛠️ CI**: the scheduled security audit's GitLeaks install is fixed
- **📦 Dependencies**: pydantic-settings 2.16.4, bcrypt 5.1.0, packaging 26.4; unused passlib removed
- **📝 Behind a reverse proxy?** After rebuilding, make sure `TRUSTED_PROXY_HOSTS` is still set for your proxy. See [Troubleshooting](docs/TROUBLESHOOTING.md).

## 🚀 Previous: v1.2.1 - Security Fixes and Dependency Sweep

**Released**: December 7, 2026 — lxml 6.2.1 (GHSA-23p9-v872-36p9, GHSA-59qx-3jjv-x996), dependency sweep, repaired Unified Security Audit.

## 🚀 Previous: v1.2.0 - Phone Menu, Play-Click Fix, Thumbnail Search

**Released**: November 30, 2026

- **📱 Phones**: a menu button opens the navigation, and the search bar no longer covers the user/logout buttons (#651); the ▶ play button is always visible on touch devices (#653)
- **▶️ Videos page**: clicking a thumbnail now only plays the video; it used to also open the artist page and abort playback (#653)
- **📅 Years**: MusicBrainz years come from the original recording instead of the top search hit, which was often a later compilation or live version (#646). Optional repair for existing videos (dry run by default, back up first): `scripts/fix_musicbrainz_years.py`
- **🖼️ Artist thumbnails**: search results show the whole image, and **Use This** now actually applies it (#647)
- **🔐 Authentication**: the "Require User Authentication" setting is removed. It never worked (the API ignored it), and a stored "disabled" value is now ignored (#648). For a trusted LAN with no login, use an authenticating reverse proxy
- **📦 Dependencies**: fastapi 0.165.0; no open security alerts
- **📝 Behind a reverse proxy?** After rebuilding, make sure `TRUSTED_PROXY_HOSTS` is still set for your proxy. See [Troubleshooting](docs/TROUBLESHOOTING.md).

📜 **[View the full changelog](CHANGELOG.md)** for v1.2.0's complete notes and every earlier release.

## 🚀 Quick Start

### Docker Deployment (Recommended)

**Simple 3-Container Architecture:**
- **mvidarr** - FastAPI application + Celery worker (managed by supervisord)
- **mariadb** - Database
- **redis** - Cache and job queue

**Installation Steps:**

1. **Clone the repository:**
   ```bash
   git clone https://github.com/prefect421/mvidarr.git
   cd mvidarr
   ```

2. **Create your environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Edit .env with your configuration:**
   ```bash
   nano .env  # or use your preferred editor
   ```

   **Required settings:**
   - `DB_PASSWORD` - Set a secure database password
   - `MYSQL_ROOT_PASSWORD` - Set a secure root password
   - `SECRET_KEY` - Generate with: `openssl rand -hex 32`
   - `MUSIC_VIDEOS_PATH` - Path to your music video collection

4. **Start MVidarr:**
   ```bash
   docker-compose up -d
   ```

5. **Access the application:**
   - Open your browser to `http://localhost:5000`
   - Default login: `admin` / `mvidarr` (change immediately)
   - Complete the first-run setup wizard

**Docker Images:**
- **Latest:** `ghcr.io/prefect421/mvidarr:latest`
- **Specific version:** `ghcr.io/prefect421/mvidarr:v1.0.4`

**What's Running:**
- All background jobs (Celery) run automatically inside the main container
- Supervisord manages both FastAPI and Celery processes
- Simple, efficient, and optimized for home users

### Manual Installation

**Prerequisites:**
- Python 3.12+
- MariaDB 11.4+ (recommended)
- FFmpeg (for video processing)

**Installation:**
```bash
# Clone and setup
git clone https://github.com/prefect421/mvidarr.git
cd mvidarr
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start FastAPI application
python fastapi_app.py
```

**Production Service:**
```bash
# Install as systemd service (recommended)
sudo cp mvidarr.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable mvidarr.service
sudo systemctl start mvidarr.service

# Check service status
sudo systemctl status mvidarr.service
```

**Access:** `http://localhost:5000`

## 📚 Documentation

### Getting Started
- **[Installation Guide](docs/installation.md)** - Docker, Manual, and Unraid installation
- **[Unraid Installation](docs/UNRAID_INSTALLATION.md)** - Complete Unraid setup guide
- **[User Guide](docs/USER-GUIDE.md)** - Feature documentation and tutorials
- **[Configuration Guide](docs/CONFIGURATION_GUIDE.md)** - Settings and customization
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions

### Advanced Topics
- **[API Documentation](docs/API_DOCUMENTATION.md)** - REST API reference and OpenAPI docs
- **[Self-Hosted Production Guide](docs/SELF_HOSTED_PRODUCTION.md)** - Production deployment with background jobs
- **[Dockerfile.production](Dockerfile.production)** - Multi-stage production build
- **[Security Implementation](docs/SECURITY_IMPLEMENTATION.md)** - Security features
- **[Architecture](docs/ARCHITECTURE.md)** - System architecture and design

## 🏗️ Architecture

MVidarr is built with modern, high-performance architecture:

- **Backend**: **FastAPI** (Python 3.12+) with async operations and advanced features
- **API Layer**: Comprehensive FastAPI with versioning, request logging, and auto-generated clients
- **Template System**: Async Jinja2 templates with performance optimization and caching
- **WebSocket Support**: Native FastAPI WebSockets for real-time features
- **Background Jobs**: **Celery + Redis** for reliable metadata enrichment and processing
- **Database**: MariaDB 11.4+ with async connection pooling and optimization
- **Frontend**: Modern HTML5/CSS3/JavaScript with ES6+ async patterns
- **Performance**: Multi-layer caching (Memory + Redis), compression, and optimization
- **Testing**: Enterprise-grade validation and load testing frameworks
- **Media Processing**: FFmpeg, yt-dlp for video downloading and processing
- **Authentication**: Secure user management with role-based access control
- **Security**: bcrypt password hashing, session management, audit logging
- **Containerization**: Optimized Docker Compose with multi-stage builds, automated monitoring, and multi-stage production images

## 🔧 Configuration

Configuration is managed through:
- Database settings (preferred for production)
- Environment variables
- Docker Compose environment files

The Docker Compose stack (`docker-compose.yml`) is entirely configured through the `.env` file you copy from `.env.example` — see the [Configuration Guide](docs/CONFIGURATION_GUIDE.md#-docker-configuration) for the full variable reference. Key ones:
```bash
# Database password (DB_HOST=mariadb is fixed by docker-compose.yml, not user-set)
DB_PASSWORD=secure_password
MYSQL_ROOT_PASSWORD=secure_root_password

# Application security
SECRET_KEY=your-secret-key

# External APIs (optional — can also be set later via the Settings UI)
YOUTUBE_API_KEY=your-youtube-key

# Redis auth (optional; Celery/Redis URLs are derived from this automatically)
REDIS_PASSWORD=your-redis-password

# Reverse proxy (required if accessing over HTTPS through nginx/Traefik/etc.)
# Without this, pages behind the proxy can fail to load with a browser
# "mixed active content" error. See docs/CONFIGURATION_GUIDE.md for a gotcha
# when the proxy shares a Docker host with MVidarr.
TRUSTED_PROXY_HOSTS=your-proxy-ip-or-hostname
CORS_ALLOWED_ORIGINS=https://your-domain.example.com
```

## 🛡️ Security

MVidarr includes comprehensive security features:

- **Multi-user authentication** with role-based access (Admin, Manager, User, ReadOnly)
- **Secure password hashing** with bcrypt
- **Session management** with secure tokens and expiration
- **Account lockout** protection against brute force attacks
- **Password reset** functionality with secure tokens
- **Audit logging** for user actions and system events
- **SQL injection prevention** with parameterized queries and ORM
- **Docker security** with non-root containers and isolated networking

## 🎯 Use Cases

- **Personal Music Video Collections** - Organize and stream your collection
- **Music Discovery** - Find new videos through integrated search
- **Media Center Integration** - Works with Plex and other media servers
- **Home Entertainment** - MvTV mode for continuous viewing
- **Music Research** - Advanced search and filtering capabilities

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `source venv/bin/activate` (Linux/macOS) or `venv\Scripts\activate` (Windows)
4. Install dev dependencies: `pip install -r requirements.txt`
5. Run tests: `pytest`

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **yt-dlp** - Video download and processing
- **MusicBrainz** - Music video metadata database
- **YouTube API** - Video discovery and streaming
- **FastAPI** - Web framework
- **MariaDB** - Database engine

## 📞 Support

- **Documentation**: Check the [docs/](docs/) directory
- **Issues**: Report bugs via GitHub Issues
- **Community**: Join our discussions

---

**MVidarr v1.0.4** - Built with ❤️ for music video enthusiasts
