# 8. Data minimisation as a control

Use this when **a vendor cannot offer post-quantum protection** and you cannot change vendor soon. If an attacker can record the traffic, the best protection is to have less worth recording, for less time.

This is a risk-reduction step, not a fix. Say so in the report.

## When to use

- The vendor's TLS or API has no hybrid key exchange (check [standards-and-vendors.md](../standards-and-vendors.md) and the vendor's own docs).
- The data has a long secrecy lifetime (P2 finding with a long `data_lifetime`).
- The path is on the public internet or crosses a network you do not control.

## Steps

1. **List what is sent.** For each vendor flow, list the fields that cross the wire (the scan's third-party list is the starting point).
2. **Cut fields.** Remove any field the vendor does not need. Ask "what breaks if we stop sending this?".
3. **Shorten life.** Reduce retention at both ends: logs, queues, caches, backups, exports. Delete on a schedule, and test that deletion works. (Deleting data is a human step if it is done outside the repo. See [../live-actions.md](../live-actions.md).)
4. **Replace with tokens.** Send an opaque id, and keep the sensitive value in your own system. Tokenisation or pseudonymisation keeps the vendor useful.
5. **Aggregate or round.** Send totals, ranges or truncated values where the vendor only needs those.
6. **Encrypt at the application layer too.** Wrap sensitive fields with a key only you hold, using a hybrid scheme if you have one, before they go to the vendor. The vendor then stores ciphertext it cannot read. (This only works if the vendor does not need the plaintext.)
7. **Add a second path.** For very sensitive data, ask the vendor for a private link, a VPN, or an in-region connection, and use hybrid or PQ options on that link where available.
8. **Put it in the contract.** Ask for a written PQ roadmap and a date. Record the answer, with the date, in the report.
9. **Re-check on a schedule.** Vendor status changes. Set a review date (for example every 6 months).

## Code and config patterns

```python
# Send only what the vendor needs
payload = {"order_id": order.id, "amount_cents": order.amount_cents}   # not name, address, card data
```

```python
# Replace a sensitive value with an opaque reference
ref = vault.tokenize(customer.email)       # your own service
send_to_vendor({"customer_ref": ref})
```

```sql
-- Retention: a scheduled job (review and run it as a human step)
-- DELETE FROM vendor_outbox WHERE created_at < NOW() - INTERVAL '30 days';
```

## Tests

- A test that the outgoing payload contains only the allowed fields (allow-list test).
- A test that a retention job removes old rows in a test database.
- A test that the tokenised value cannot be reversed without your service.

## Rollback

Fields can be added back. Deleted data cannot be restored, so take the retention steps last, after review, and keep backups only as long as policy allows.

## Vendor dependencies

All of them. Record: vendor, what they offer for PQ (date-stamped, with a source, or marked VERIFY), what you changed, who owns the follow-up, and the next review date.
