headers = {'Content-Type': 'application/json'}
velog_url = "https://v3.velog.io/graphql"

get_posts_query = """
query Posts($cursor: ID, $username: String, $limit: Int) {
  posts(input: {cursor: $cursor, username: $username, limit: $limit}) {
    id
    title
    body
    released_at
    series {
        id
        name
    }
  }
}
"""

get_series_query = '''
    query UserSeriesList($username: String!) {
      seriesList(input: {username: $username}) {
        id
        name
      }
    }
'''
