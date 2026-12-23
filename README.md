# Pantry Expiry API

Find which pantry items to use first by requesting items with expiry dates in an upcoming window.

## Skills demonstrated

Python HTTP API design and query validation. The API returns JSON and sorts matches by expiry date, then by item name.

## Setup and example

Use Python 3.10 or newer. There are no package dependencies. From the project directory, start the server:

```sh
python3 pantry.py --port 8000
```

In another terminal, query the built-in synthetic pantry and run the tests:

```sh
curl 'http://127.0.0.1:8000/expiring?as_of=2027-01-01&days=3'
python3 -m unittest -v
```

The date window includes both endpoints, from January 1 through January 4.

```json
{"items":[{"name":"Yogurt","expires_on":"2027-01-01"},{"name":"Tofu","expires_on":"2027-01-04"}]}
```

## Limitations

This local read-only demo uses fixed synthetic data and date-only comparisons. It has no persistence, authentication, or inventory editing.

## Resume bullet

Built a Python JSON API that filters pantry inventory by expiry date. Tested inclusive boundaries, sorted results, and rejection of duplicate query parameters against a running local server.
