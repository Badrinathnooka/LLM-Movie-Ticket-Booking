from flask import Flask, request, jsonify
import re

app = Flask(__name__)

def q(s):
    return s.replace('"', '\\"')

@app.route("/parse", methods=["POST"])
def parse():
    data = request.get_json() or {}
    text = (data.get("text") or "").strip()
    t = text.lower()

    if not t:
        return jsonify({"graphql": None, "note": "Empty input"}), 400

    # ---------------- CREATE MOVIE ----------------
    m = re.search(r"create (?:a )?movie(?: with)? (.+)", t)
    if m:
        rest = m.group(1)
        props = {}

        # id
        idm = re.search(r'(?:id|ids)[=: ]+([^\s,]+)', rest)
        if idm:
            props["ids"] = idm.group(1).strip()

        # title
        titlem = re.search(r'title[=: ]+"([^"]+)"', text)
        if titlem:
            props["title"] = titlem.group(1)
        else:
            title2 = re.search(r"title[=: ]+([^\s]+)", rest)
            if title2:
                props["title"] = title2.group(1)

        # year
        yearm = re.search(r"year[=: ]+(\d{4})", rest)
        if yearm:
            props["year"] = yearm.group(1)

        # runtime
        runtime = re.search(r"runtime[=: ]+(\d+)", rest)
        if runtime:
            props["runtime"] = runtime.group(1)

        # rating
        rating = re.search(r"rating[=: ]+(\d+\.?\d*)", rest)
        if rating:
            props["rating"] = rating.group(1)

        # revenue
        revenue = re.search(r"revenue[=: ]+(\d+\.?\d*)", rest)
        if revenue:
            props["revenue"] = revenue.group(1)

        if "title" not in props:
            return jsonify({"graphql": None, "note": "No title detected"}), 400

        fields = []
        for k, v in props.items():
            if v.replace(".", "").isdigit():
                fields.append(f'{k}: {v}')
            else:
                fields.append(f'{k}: "{q(v)}"')

        gql = f"""
        mutation {{
          createMovies(input: [{{
            {', '.join(fields)}
          }}]) {{
            movies {{
              ids title year runtime rating revenue
            }}
          }}
        }}
        """
        return jsonify({"graphql": gql})

    # ---------------- DELETE MOVIE ----------------
    m = re.search(r"(?:delete|remove) movie(?: with id)? ([a-z0-9_]+)", t)
    if m:
        mid = m.group(1)
        gql = f"""
        mutation {{
          deleteMovies(where: {{ ids: "{q(mid)}" }}) {{
            nodesDeleted
          }}
        }}
        """
        return jsonify({"graphql": gql})

    # ---------------- UPDATE MOVIE ----------------
    m = re.search(r"(?:update|change) movie ([a-z0-9_]+) .* (?:set|to) (.+)", t)
    if m:
        mid = m.group(1)
        value = m.group(2)

        # title update
        titlem = re.search(r'title[=: ]+"([^"]+)"', text)
        if titlem:
            new_title = titlem.group(1)
            gql = f"""
            mutation {{
              updateMovies(where: {{ ids: "{q(mid)}" }},
                           update: {{ title: "{q(new_title)}" }}) {{
                movies {{ ids title }}
              }}
            }}
            """
            return jsonify({"graphql": gql})

        # year update
        yearm = re.search(r"year[=: ]+(\d{4})", value)
        if yearm:
            new_year = yearm.group(1)
            gql = f"""
            mutation {{
              updateMovies(where: {{ ids: "{q(mid)}" }},
                           update: {{ year: {new_year} }}) {{
                movies {{ ids title year }}
              }}
            }}
            """
            return jsonify({"graphql": gql})

    # ---------------- QUERY MOVIES ----------------
    if "show all movies" in t or "list movies" in t:
        gql = """
        query {
          movies {
            ids title year rating
          }
        }
        """
        return jsonify({"graphql": gql})

    # find by title contains
    m = re.search(r'title .* "([^"]+)"', text)
    if m:
        phrase = m.group(1)
        gql = f"""
        query {{
          movies(where: {{ title_CONTAINS: "{q(phrase)}" }}) {{
            ids title year rating
          }}
        }}
        """
        return jsonify({"graphql": gql})

    # fallback
    return jsonify({"graphql": None, "note": "No mapping for input"}), 400


if __name__ == "__main__":
    app.run(port=5001)
