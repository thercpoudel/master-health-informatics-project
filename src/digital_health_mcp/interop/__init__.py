"""Cross-standard interoperability flows between the three connectors.

The DHIS2, FHIR and OCL connectors are deliberately independent; this
package is the one place that composes them:

* ``measure_report`` -- DHIS2 aggregate analytics -> HL7 FHIR R5
  ``MeasureReport`` resources (the ADX-on-FHIR pattern), with period
  conversion that refuses to guess on non-Gregorian DHIS2 calendars.
* ``codings`` -- validate every ``Coding`` inside a FHIR resource against the
  OCL terminology service and report the result as a FHIR
  ``OperationOutcome``, optionally with cross-terminology translations.

Pure transformation functions live in their own modules so they can be
tested and evaluated without any server; ``tools`` wires them up as MCP
tools.
"""
