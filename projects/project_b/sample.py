def fetch_records(db, query):
    results = execute_query(db, query)
    return filter_results(results)


def execute_query(db, query):
    return db.run(query)


def filter_results(results):
    return [r for r in results if r]


def aggregate(records):
    filtered = filter_results(records)
    return {"count": len(filtered), "data": filtered}


def report(db, query):
    records = fetch_records(db, query)
    return aggregate(records)
