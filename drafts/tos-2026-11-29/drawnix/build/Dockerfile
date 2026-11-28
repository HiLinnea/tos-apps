# UNBUILT DRAFT. No Docker runtime was available when this file was written.
# Do not publish or submit an image built from this file until the checklist in
# ../../compliance/RUNTIME-TEST-CHECKLIST.md passes for the target architecture.
#
# Purpose: keep the upstream Drawnix web app, remove its unconditional Umami
# analytics tag, and give the scratch-based static server a real HTTP probe.
# The upstream image ships only /busybox-httpd and has no shell, wget or curl,
# so a probe binary has to be added explicitly.

FROM busybox:1.37.0 AS probe

FROM pubuzhixing/drawnix:v0.4.1@sha256:1faa5576e4bb70fc6d78a0f0d9b406dd4db9f966a96c53d62ed05b7b02f31c43

# Build-time copies run as root; runtime user is restored below.
USER root
# Static busybox provides `wget` for the health probe. BusyBox is GPL-2.0:
# redistributing this image requires its licence text and corresponding source,
# see README.md in this directory.
COPY --from=probe /bin/busybox /bin/busybox
COPY index.html /home/static/index.html
USER static

# Served on 8080 to avoid binding a privileged port as a non-root user.
CMD ["/busybox-httpd", "-f", "-v", "-p", "8080", "-c", "httpd.conf"]
