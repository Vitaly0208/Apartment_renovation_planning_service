def account_navigation(request):
    return {"can_view_statistics": request.user.has_perm("estimates.view_statistics")}
