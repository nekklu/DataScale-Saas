from datascale.db import get_conn, seed_demo_data


def main() -> None:
    conn = get_conn()
    seed_demo_data(conn, force=False, n=100)
    print("Random demo data seeded (if inventory was empty).")


if __name__ == "__main__":
    main()

