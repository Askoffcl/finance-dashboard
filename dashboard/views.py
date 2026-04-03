import json
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Max, Q
from .models import Transaction
from .forms import TransactionForm


def dashboard(request):
    role = request.session.get('role', 'viewer')

    if request.method == 'POST' and 'role' in request.POST:
        request.session['role'] = request.POST.get('role')
        return redirect('dashboard')

    transactions = Transaction.objects.all().order_by('-date')

    search_query = request.GET.get('search', '')
    filter_type = request.GET.get('type', '')
    sort_by = request.GET.get('sort', '-date')

    if search_query:
        transactions = transactions.filter(
            Q(description__icontains=search_query) |
            Q(category__icontains=search_query)
        )

    if filter_type:
        transactions = transactions.filter(transaction_type=filter_type)

    transactions = transactions.order_by(sort_by)

    total_income = sum(
        transaction.amount for transaction in transactions
        if transaction.transaction_type == 'income'
    )

    total_expense = sum(
        transaction.amount for transaction in transactions
        if transaction.transaction_type == 'expense'
    )

    total_balance = total_income - total_expense

    highest_category = (
        Transaction.objects
        .filter(transaction_type='expense')
        .values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
        .first()
    )

    largest_expense = (
        Transaction.objects
        .filter(transaction_type='expense')
        .aggregate(Max('amount'))['amount__max']
    )

    category_data = (
        Transaction.objects
        .filter(transaction_type='expense')
        .values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    category_labels = [item['category'] for item in category_data]
    category_totals = [float(item['total']) for item in category_data]

    form = TransactionForm()

    context = {
        'transactions': transactions,
        'role': role,
        'form': form,
        'total_income': total_income,
        'total_expense': total_expense,
        'total_balance': total_balance,
        'highest_category': highest_category,
        'largest_expense': largest_expense,
        'category_labels': json.dumps(category_labels),
        'category_totals': json.dumps(category_totals),
        'search_query': search_query,
        'filter_type': filter_type,
        'sort_by': sort_by,
    }

    return render(request, 'dashboard/dashboard.html', context)


def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)

        if form.is_valid():
            form.save()

    return redirect('dashboard')


def edit_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id)

    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)

        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TransactionForm(instance=transaction)

    return render(request, 'dashboard/edit_transaction.html', {
        'form': form,
        'transaction': transaction
    })


def delete_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id)
    transaction.delete()
    return redirect('dashboard')