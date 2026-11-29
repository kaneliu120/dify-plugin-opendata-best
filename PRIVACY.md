## Privacy Policy

This plugin lets Dify apps read structured public web data from the OpenData Best service
(https://shop.opendata.best) with the user's own OpenData Best API key. It is published by the
operator of OpenData Best.

### Data Collection

The plugin itself collects nothing, stores nothing and has no analytics or telemetry. While a tool
runs it handles:

- **OpenData Best API key.** Entered by the user as a secret credential and held by Dify. The plugin
  sends it only in the `Authorization` header of requests to `https://ai.opendata.best/mcp`. It is
  never logged, returned in tool output or sent anywhere else.
- **Tool inputs.** The search words, site slug, endpoint name, endpoint arguments (for example a
  product keyword, a city or a listing URL on a supported site), the row cap, job IDs and offsets
  that the workflow, agent or user passes to a tool.
- **Results.** The rows and job metadata the service returns, which the plugin passes back to Dify.

The plugin does not collect names, email addresses or other personal data about the Dify user.

### Data Usage

The plugin contacts one service, the OpenData Best API at `ai.opendata.best`, to search the
catalog, describe a source, run a collection job, read job results and read the account balance.
OpenData Best processes the tool inputs to run the request and keeps account, billing and usage
records under its own policy:

- Privacy Policy: https://shop.opendata.best/pages/privacy
- Terms of Service: https://shop.opendata.best/pages/terms

The plugin does not share data with any other party.

### Data Retention

The plugin keeps no data after a call returns. Retention of account, billing and job records on the
OpenData Best side is described in its Privacy Policy. Users can revoke the API key at any time in
their OpenData Best account and can request deletion of their account data through
https://shop.opendata.best/pages/contact.

### Contact

Privacy questions: kane@opendata.best. Source and issues:
https://github.com/kaneliu120/dify-plugin-opendata-best.
