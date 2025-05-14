from flask import Flask, render_template, request  # import the following functions from the flask library
import sqlite3
from sqlite3 import Error

app = Flask(__name__)
DATABASE = "tags.db"


def create_connection(db_file):
    """
    Creates a connection to the database
    :param db_file: the name of the file
    :return: connection - a connection to the database
    """
    try:
        connection = sqlite3.connect(db_file)
        return connection
    except Error as e:
        print(e)
    return None


def get_data_list(database, query, field_parameter=''):
    con = create_connection(database)
    cur = con.cursor()
    if field_parameter != '':
        cur.execute(query, (field_parameter,))
    else:
        cur.execute(query)
    tag_list = cur.fetchall()  # contains all the tags that fulfill the query command
    con.close()
    return tag_list

@app.route('/')
def render_home():  # put application's code here
    return render_template("index.html", types=get_types())


@app.route('/tags/<tag_type>')  # if webpage address goes to this run the following function
def render_webpage(tag_type):
    title = tag_type.upper()
    columns = ['Tag', 'Description']
    # get the tag and description data values FROM the database but only if the type field is 'HTML'
    query = "SELECT tag, description FROM html_tags WHERE type=?"  # basically the command we will have
    tag_list = get_data_list(DATABASE, query, field_parameter=title)
    return render_template("webtags.html", tags=tag_list, title=title, types=get_types(), fields=columns)


@app.route('/cars')
def render_cars():
    sort = request.args.get('sort')
    if sort is None:
        sort='make'
    query = "SELECT * FROM games ORDER BY " + sort
    games_list = get_data_list(DATABASE, query)

    title = 'CARS'
    columns = ['Make', 'Model', 'Year From']

    return render_template("cars.html", tags=games_list, title=title, types=get_types(), fields=columns)


@app.route('/cars')
def render_cars_page():
    pass


@app.route('/search', methods=['GET', 'POST'])
def render_search():
    """
    function to find all the records which contain the search item
    :parameters
    :POST contains the search value
    :return: a rendered page
    """

    search = request.form['search']  # contains the inputted words in the search bar
    title = "Search for " + search  # the top title of the base.html <title>
    query = "SELECT tag, description FROM html_tags WHERE " \
            "tag like ? OR description like ?"
    search = "%" + search + "%"

    con = create_connection(DATABASE)
    cur = con.cursor()
    cur.execute(query, (search, search))
    tag_list = cur.fetchall()
    con.close()

    return render_template("webtags.html", tags=tag_list, title=title, types=get_types())


def get_types():
    con = create_connection(DATABASE)
    query = "SELECT DISTINCT type FROM html_tags ORDER BY type ASC"
    cur = con.cursor()
    cur.execute(query)
    types = cur.fetchall()

    for i in range(len(types)):
        types[i] = types[i][0]

    return types


if __name__ == '__main__':
    app.run()
