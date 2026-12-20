"""Checks on AOP records that the schema alone cannot express.

Every check takes records that are already in the schema's shape (an ``Event``
or an ``Aop`` as a dictionary). Converting a record from another source into
that shape is the job of whatever holds the source, never of this package.

- ``event_level``: a screening report on whether an Event's level of biological
  organization agrees with its own description.
- ``aop_rules``: the rules on an AOP's Key Events (one Molecular Initiating
  Event, at the Molecular level; at most one Adverse Outcome per level).
"""
