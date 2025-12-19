#  categories routes
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.category import Category
from app.utils.validators import is_valid_username ,table_raw_colors , is_valid_num , login_required , role_required   


categories_rt = Blueprint("categories", __name__, url_prefix="/category")

# Add Event  page
@categories_rt.route("/all_category")
@login_required
@role_required("admin", "manager", "sales")
def all_category():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    all_category = Category.get_all(offset=offset, per_page=per_page)
    return render_template("admin/all_category.html", all_category=all_category, page=page ,table_raw_colors = table_raw_colors )

# Add Event  page
@categories_rt.route("/add_category" , methods=['POST', 'GET'])
@login_required
@role_required("admin", "manager", "sales")
def add_category():
    if request.method == "POST":
        category_name = request.form.get("category_name")

        # Basic validation
        if not category_name :
            flash("All fields are required.", "danger")
            return redirect(url_for("categories.add_category"))

        if not is_valid_username(category_name):
            flash("Invalid Category name. use character number or spces. ","danger")
            return  redirect(url_for("categories.add_category"))

        new_category = Category(category_name=category_name)
        new_category.save()

        flash("Category has been created successfully..!", "success")
        return redirect(url_for("categories.add_category"))
    
    return render_template("admin/add_category.html")

# Add Event  page
@categories_rt.route("/update_category" , methods=['POST', 'GET'])
@login_required
@role_required("admin", "manager", "sales")
def update_category():
    category_id = request.form.get("category_id") or request.args.get("category_id")
    category_obj = Category(category_id=category_id)
    category_detail = category_obj.category_detail()

    if request.method == "POST":
        category_name = request.form.get("category_name")
        if not category_name :
            flash("All fields are required.", "danger")
            return redirect(url_for("categories.update_category"))

        if not is_valid_username(category_name):
            flash("Invalid Category name. use character number or spces. ","danger")
            return  redirect(url_for("categories.update_category"))

        update_category = Category(category_id= category_id, category_name=category_name)
        update_category.update()

        flash("Category has been updated successfully..!", "success")
        return redirect(url_for("categories.all_category"))
    
    return render_template("admin/update_category.html",category_detail=category_detail)

@categories_rt.route("/delete_category" , methods= ['POST' , 'GET' ])
def delete_category():
    if request.method == "POST":
        category_id = request.form.get('category_id')
        
        if not is_valid_num(category_id):
            flash("Invalid Category ID. It should be number. ","danger")
            return  redirect(url_for("categories.all_category"))
        
        data = Category(category_id=category_id)
        data.delete()

        flash("Category has been Deleted successfully..!", "success")
        return redirect(url_for("categories.all_category"))

    return render_template("admin/all_category.html")