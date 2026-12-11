# Privacy Policy — TOS packaging for third-party applications

Last updated: 2026-12-10
Publisher: Linnea (TOS developer account 127)
Contact: open an issue at https://github.com/HiLinnea/tos-apps/issues

## 1. Scope

This policy covers the **TOS packages** published under this developer account.
Each package is a deployment wrapper: a `config.ini`, a language file, an icon
and a `docker-compose.yml` that references an **unmodified upstream container
image**. This developer does not operate any server that receives your data.

## 2. What the packaging itself collects

Nothing. The packages contain no analytics, no telemetry, no advertising SDK and
no remote logging. The wrapper does not phone home, and these repositories do not
receive any information about installations.

## 3. What the application collects

Data handling is determined by the upstream application you install, not by this
packaging. Every application description states the concrete behaviour we could
verify, and where the upstream documentation and the shipped image disagreed we
recorded the observation from the image itself. Before deploying an application
that stores personal data, read the note shown in App Center plus the upstream
project's own privacy documentation.

## 4. Where your data is stored

Wherever an application persists state, it does so in a **bind mount under the
platform application data directory**, typically
`/Volume<N>/DockerAppData/<appid>/`. Data stays on your TNAS. Nothing is copied
to this developer or to any third party by the packaging.

## 5. Retention

Retention is controlled by the application and by you:

- deleting the application data folder removes the data permanently;
- uninstalling the application with the "delete data" option removes it as well;
- some applications keep their own retention settings (for example a message
  cache). Those defaults are documented in the application's App Center notes.

## 6. Your rights: access, correction, deletion

Because all data is on hardware you control, you exercise these rights directly:

1. **Access** — read the files under
   `/Volume<N>/DockerAppData/<appid>/`, or use the application's own export.
2. **Correction** — edit the data in the application UI, or stop the container
   and edit the underlying files.
3. **Deletion** — stop and uninstall the application, choosing to delete its
   data folder, or delete `/Volume<N>/DockerAppData/<appid>/` manually.

Backups you created are outside the application and must be deleted separately.
There is no third party to contact for erasure, because no third party holds the
data.

## 7. Security measures

- Containers run as a **non-root UID:GID** (`1000:1000` unless the application
  notes state otherwise) and never use `privileged` mode or host networking.
- Persistent data is confined to the application data directory.
- Where an application has no access control of its own, the App Center notes say
  so explicitly and recommend LAN-only use plus a TLS-terminating reverse proxy.
- Secrets that an application requires are generated locally at first start and
  stored inside the data directory with owner-only permissions; they are never
  baked into the package and never transmitted anywhere.

## 8. Third-party sharing

The packaging shares nothing. Some applications talk to third-party services you
configure yourself — model providers, notification gateways, metadata providers,
PT trackers, cloud sync endpoints and so on. Those transfers are initiated by the
application with your credentials, and the destinations are listed in
[THIRD-PARTY-APIS.md](THIRD-PARTY-APIS.md) together with what is sent.

Browser-side behaviour deserves a separate mention: a page served by an
application can load scripts from third-party domains regardless of container
network restrictions. Where we detected such a script in the shipped image we
either removed it in a derived image or disclosed it in the application notes.

## 9. Changes

Material changes to this policy will be committed to this repository with an
updated date above. Because the packages are versioned, the policy that applied
to a given version remains available in the repository history.

## 10. Contact and complaints

Issues: https://github.com/HiLinnea/tos-apps/issues
Developer platform: https://developer.terra-master.com

If you believe a package handles data in a way this policy does not describe,
please open an issue; verified problems will be fixed in a new version or the
package will be withdrawn.
