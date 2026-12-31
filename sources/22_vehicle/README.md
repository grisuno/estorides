# 22. Vehicles — patentes / license plates

Vehicle lookup sources route on `query_type: plate` (`applies_to: [plate]`).
A plate is normalized to uppercase compact alphanumeric (Chile `BBBB11`,
`AB1234`, `CL:BBB010`; other countries `CC:<plate>` or auto-detected formats).

Shipped sources (all `contact: none`, no owner data unless the provider's
authorised API returns it):

- `patenteschile_consulta` — **keyless** JSON query (`/api/consulta`), the
  historical vehicle base (up to 2013). Public, no registration.
- `patenteschile_vehicle` — key in `ESTORIDES_SRC_PATENTESCHILE_KEY`
  (`Authorization: Bearer ...`), official publication API; no owner.
- `boostr_vehicle` — key in `ESTORIDES_SRC_BOOSTR_KEY` (`x-api-key`);
  owner name/RUT only when the operator's plan allows it.
- Built-in `patenteschile_publicacion` — keyless scrape of the current
  Registro Civil publication JSON that the PatentesChile page itself reads
  (`/p/<prefix>.json`), filtered to the requested plate. It is merged into
  the normal observation pipeline (`plate_web.py`) and needs no key.

Sites with CAPTCHA (`rrvv.fiscalizacion.cl`), email/recaptcha forms
(Autofact) or ClaveÚnica (`registrocivil.cl`) are intentionally not
bypassed. To add another country, drop a YAML here with
`applies_to: [plate]` and `parser: vehicle` (or a `parse:` block); it is
picked up automatically.
