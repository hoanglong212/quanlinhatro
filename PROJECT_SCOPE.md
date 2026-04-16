# TroLy MVP

## Goal

A boarding-house rental management system for landlords.

## MVP

- Manage rooms
- Manage contracts
- Enter electricity/water readings
- Generate invoices
- Tenant can mark invoice as paid
- Owner confirms payment
- Simple invoice messages
- Owner dashboard

## Constraints

- MVP only
- No microservices
- No websocket
- Manual payment only
- Payment statuses: unpaid, pending_confirmation, paid

## Stack

- Frontend: React + Vite + Tailwind
- Backend: FastAPI
- Database: MySQL
- ORM: SQLAlchemy
- Auth: JWT
