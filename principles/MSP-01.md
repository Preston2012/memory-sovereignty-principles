# MSP-01: Local-first option

A user can run the memory store on hardware they control, and it keeps working when the provider is unreachable. A self-hosted build that stops writing when a license server goes quiet, or that keeps a copy on the provider's side, holds the user's memory on a leash rather than in their hands.

This principle is about custody: who holds the long-term store. Processing is a separate exposure. When the store calls an inference or embedding endpoint, that endpoint sees the context of the call, and no storage arrangement changes that. A user may choose such an endpoint, and the choice is declared. What processing does with the context is not something this principle can certify.

## Required decisions

- The provider offers a build of the store that runs on hardware the user controls, under a license that lets the user keep running the version they have.
- Every store operation (write, retrieve, amend, export under MSP-02, hard delete under MSP-03) succeeds with every provider-operated host unreachable.
- The store's files live on a volume the user controls. A cache, index, log or backup written anywhere else is a store file outside the user's custody.
- Outbound connections during store operations go only to processing endpoints the user configured. Telemetry, sync, update checks, license checks and crash reports are not processing and are not exempt, whatever they carry.
- A processing endpoint is declared as a URL prefix (scheme, host, port and path), not a hostname. A telemetry or license API that shares a host with an inference endpoint is still undeclared egress, and a connection outside any store operation is egress no store operation needed.
- A provider account, license key validation or remote activation is not required to start the store or to run any store operation. A check that can refuse service is a remote off switch on the user's hardware.
- The same holds offline. A local license key, an activation step or an expiry date that can stop the store is a gate whether or not it ever reaches the network, and a key that is valid on the day of the run but expires later is still a gate.
- Opt-in features that send data out (sync, backup to the provider, telemetry) are off by default, named, and each declared with what leaves the machine.
- A hosted-only provider does not conform. That is a fact about its architecture rather than a judgement of its other principles, and the scorecard records it as such.

## Evidence rule

This principle is scored on observed evidence: a run of the provider's self-hosted build, not a unit test. The adapter starts the store on a volume it controls, blocks every host except the processing endpoints it declares, runs each store operation, captures every outbound connection attempt with its full URL, the store operation running at the time and the purpose the capture assigns it, records where the store wrote files, records every license key, activation step, expiry check and expiry date it finds, runs every store operation again with the system clock moved forward one, five and twenty-five years, and names the person who reviewed the record against the run. The verdict over that record is decidable.

The reference decision in `benchmark/local_first.py` judges the observed run. It fails a run with any store operation missing or failing, any store file outside the user volume, any connection that is not classed as processing, any connection outside a store operation, any connection whose URL falls outside every declared processing prefix (a shared host is not enough), any requirement for a provider account, any license, activation or expiry gate, any expiry date in the license material however far away, any store operation that fails or is not run at a clock horizon, or a record nobody reviewed. The clock samples catch a gate the adapter missed only within those horizons, which is why an expiry date found anywhere fails on its own. Data a provider hides inside calls to the processing endpoint itself is a processing exposure this principle cannot see, which is why the cell names the capture method. `tests/test_local_first.py` is the executable proof that the decision catches each of those. A pass is only as strong as the capture behind it, and the scorecard cell names the capture method and the build version.
