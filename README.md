# udphop

Ansible role for [udphop](https://github.com/cnbatch/udphop) on Linux with systemd.
Installs the release binary and runs multiple named client, server or relay instances.

## Install

`ansible-galaxy role install foi.udphop`

or

```yaml
# requirements.yml
roles:
  - name: foi.udphop
```

```sh
ansible-galaxy role install -r requirements.yml
```

## Example

```yaml
- name: Deploy udphop server
  hosts: servers
  become: true
  roles:
    - role: foi.udphop
  vars:
    udphop_configs:
      udptunint:
        mode: server
        listen_port: 3000
        destination_port: 51820
        destination_address: 127.0.0.1
        encryption_algorithm: AES-GCM
        encryption_password: "{{ vault_udphop_password }}"
```

The key `udptunint` creates `/etc/udphop/udptunint.conf` and enables
`udphop@udptunint.service`. For relay mode, use nested
`listener` and `forwarder` dictionaries to generate the corresponding INI sections. Store passwords in
Ansible Vault. Config files are installed as `root:udphop`, mode `0640`.

Client configuration on another host:

```yaml
udphop_configs:
  udptunint:
    mode: client
    listen_on: 127.0.0.1
    listen_port: 51821
    destination_address: 203.0.113.10
    destination_port: 3000
    dport_refresh: 60
    encryption_algorithm: AES-GCM
    encryption_password: "{{ vault_udphop_password }}"
```

## Relay example

To route traffic through a relay, use this topology:

```text
client -> relay (203.0.113.20:4000) -> server (203.0.113.10:3000) -> udptunint (127.0.0.1:51820)
```

On the relay host:

```yaml
udphop_configs:
  udptunint-relay:
    mode: relay
    listener:
      listen_port: 4000
      encryption_algorithm: AES-GCM
      encryption_password: "{{ vault_udphop_password }}"
    forwarder:
      destination_address: 203.0.113.10
      destination_port: 3000
      encryption_algorithm: AES-GCM
      encryption_password: "{{ vault_udphop_password }}"
```

`listener` accepts connections from the client. `forwarder` connects to the
udphop server. These dictionaries produce `[listener]` and `[forwarder]` sections
in `/etc/udphop/udptunint-relay.conf`, used by `udphop@udptunint-relay.service`.
See the upstream [relay mode documentation](https://github.com/cnbatch/udphop/blob/v1.1.8/docs/relay_mode_en.md).

On the client host, point the client at the relay:

```yaml
udphop_configs:
  udptunint:
    mode: client
    listen_on: 127.0.0.1
    listen_port: 51821
    destination_address: 203.0.113.20
    destination_port: 4000
    dport_refresh: 60
    encryption_algorithm: AES-GCM
    encryption_password: "{{ vault_udphop_password }}"
```

Use the server configuration from the first example on `203.0.113.10`.
Both examples use a single destination port on each hop.

## Variables

See [defaults/main.yml](defaults/main.yml) for all defaults.

| Variable | Default | Purpose |
| --- | --- | --- |
| `udphop_version` | `1.1.8` | Pinned release version, without `v` |
| `udphop_architecture` | Detected `x64` or `arm64` | Release architecture |
| `udphop_install_url` | GitHub musl `.tar.bz2` asset | Override for a custom release archive containing `udphop` |
| `udphop_install_checksum` | Official SHA256 for the pinned release | Override together with a custom URL/version |
| `udphop_binary_path` | `/usr/local/bin/udphop` | Installed executable |
| `udphop_config_path` | `/etc/udphop` | Config directory |
| `udphop_cache_path` | `/var/cache/udphop` | Download and extraction cache |
| `udphop_configs` | `{}` | Mapping of instance names to parameter dictionaries |
| `udphop_user`, `udphop_group` | `udphop` | Service account |
| `udphop_unit_options` | `{}` | Override or extend default systemd Unit options |
| `udphop_service_options` | `{}` | Override or extend default systemd Service options |

Tags: `udphop-install` (installation and configuration), `udphop-configure`
(configuration only; requires an existing binary and service account).

## Tests

Install the development dependencies and run Molecule with Docker available:

```sh
python -m pip install -r requirements.in
molecule test
```

| Ansible | ansible-core | Python |
| --- | --- | --- |
| 12 | 2.19 | 3.12, 3.13 |
| 13 | 2.20 | 3.12, 3.13, 3.14 |
| 14 | 2.21 | 3.12, 3.13, 3.14 |
| 15 | 2.22 | 3.13, 3.14, 3.15 |

 To select Ubuntu locally, run
`MOLECULE_OS=ubuntu2404 molecule test`.

## License

MIT
