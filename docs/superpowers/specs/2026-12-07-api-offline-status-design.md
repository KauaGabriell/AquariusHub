# API Offline Status Styling

## Goal

Make the API-offline state easier to scan without increasing the status card's
visual weight.

## Design

Keep the existing card layout and status content. Present “Offline” as the
primary status in red. Render “Erro: {error}” beneath it as smaller,
regular-weight supporting text, with a constrained readable width and natural
line wrapping for long messages. Do not change the online or loading states,
request behavior, or error content.

## Verification

Check the offline state with both a short and a long error message. Confirm that
the status remains prominent, the error wraps without overflowing the card, and
the existing online and loading states are unchanged.
