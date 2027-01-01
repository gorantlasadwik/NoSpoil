FROM debian:trixie-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends kodi kodi-bin kodi-eventclients-kodi-send mpv vlc vlc-plugin-base vlc-plugin-qt vlc-plugin-video-output xvfb xauth xdotool x11-utils dbus-x11 fonts-dejavu-core libgl1-mesa-dri python3 ffmpeg && useradd --create-home tester
USER tester
WORKDIR /home/tester
ENV LIBGL_ALWAYS_SOFTWARE=1
