# UNBUILT DRAFT. No Docker runtime was available when this file was written.
# Do not publish or submit an image built from this file until
# ../../compliance/RUNTIME-TEST-CHECKLIST.md passes for the target architecture.
#
# Why this image exists:
#   The official image runs nginx as root and listens on port 80, which a
#   non-root container user cannot bind. TOS requires an explicit non-root
#   compose user, so the server is moved to 8080 with all writable paths under
#   /tmp, and a static probe binary is added because the Debian nginx image
#   ships no reliable HTTP client for a health check.

FROM busybox:1.37.0 AS probe

FROM excalidraw/excalidraw@sha256:f7ee194addd607bf831d2af0f0a34463dd4225e426cf35199ef0b12a803398e9

USER root
COPY --from=probe /bin/busybox /bin/busybox
COPY nginx.conf /etc/nginx/nginx.conf
COPY index.html /usr/share/nginx/html/index.html
RUN mkdir -p /tmp/nginx/body /tmp/nginx/proxy /tmp/nginx/fastcgi /tmp/nginx/uwsgi /tmp/nginx/scgi \
    && chown -R nginx:nginx /tmp/nginx
USER nginx

EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
