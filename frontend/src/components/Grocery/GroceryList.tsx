import React, { useState, useEffect, useCallback } from "react";
import client from "../api/client";
import { formatNgn } from "../utils/format";

interface GroceryItem {
  id: number;
  name: string;
  quantity: number;
  unit: string;
  estimated_price: number | null;
  actual_price: number | null;
  is_purchased: boolean;
}

interface GroceryListType {
  id: number;
  name: string;
  is_active: boolean;
  items: GroceryItem[];
}

export default function GroceryList(): React.ReactElement {
  const [lists, setLists] = useState<GroceryListType[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeListId, setActiveListId] = useState<number | null>(null);
  const [newItemName, setNewItemName] = useState("");
  const [newItemPrice, setNewItemPrice] = useState("");

  const fetchLists = useCallback(async () => {
    try {
      setLoading(true);
      const res = await client.get("/grocery/lists");
      const data: GroceryListType[] = res.data;
      setLists(data);
      if (data.length > 0 && !activeListId) {
        setActiveListId(data[0].id);
      }
      setError(null);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load grocery lists");
    } finally {
      setLoading(false);
    }
  }, [activeListId]);

  useEffect(() => {
    fetchLists();
  }, []);

  const activeList = lists.find((l) => l.id === activeListId);

  async function toggleItem(listId: number, itemId: number, isPurchased: boolean) {
    try {
      await client.patch(`/grocery/lists/${listId}/items/${itemId}`, {
        is_purchased: !isPurchased,
      });
      setLists((prev) =>
        prev.map((l) =>
          l.id === listId
            ? {
                ...l,
                items: l.items.map((item) =>
                  item.id === itemId ? { ...item, is_purchased: !isPurchased } : item
                ),
              }
            : l
        )
      );
    } catch {
      // silent fail for toggle
    }
  }

  async function addItem() {
    if (!newItemName.trim() || !activeListId) return;
    try {
      const res = await client.post(`/grocery/lists/${activeListId}/items`, {
        name: newItemName.trim(),
        estimated_price: newItemPrice ? parseFloat(newItemPrice) : null,
        quantity: 1,
        unit: "pcs",
      });
      const newItem: GroceryItem = res.data;
      setLists((prev) =>
        prev.map((l) =>
          l.id === activeListId ? { ...l, items: [...l.items, newItem] } : l
        )
      );
      setNewItemName("");
      setNewItemPrice("");
    } catch {
      // silent fail
    }
  }

  async function removeItem(listId: number, itemId: number) {
    try {
      await client.delete(`/grocery/lists/${listId}/items/${itemId}`);
      setLists((prev) =>
        prev.map((l) =>
          l.id === listId
            ? { ...l, items: l.items.filter((item) => item.id !== itemId) }
            : l
        )
      );
    } catch {
      // silent fail
    }
  }

  if (loading) {
    return (
      <div className="p-4">
        <div className="animate-pulse space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-12 bg-slate-200 dark:bg-slate-700 rounded-md" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 text-red-600 dark:text-red-400" role="alert">
        {error}
      </div>
    );
  }

  return (
    <div className="p-4 max-w-2xl mx-auto">
      <h2 className="text-xl font-semibold text-slate-900 dark:text-white mb-4">
        Grocery Lists
      </h2>

      {lists.length > 1 && (
        <div className="flex gap-2 mb-4 overflow-x-auto pb-2">
          {lists.map((list) => (
            <button
              key={list.id}
              onClick={() => setActiveListId(list.id)}
              className={`px-4 py-2 rounded-md text-sm font-medium whitespace-nowrap transition-colors ${
                list.id === activeListId
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-600"
              }`}
            >
              {list.name}
            </button>
          ))}
        </div>
      )}

      {activeList ? (
        <div className="bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700">
          <div className="p-4 border-b border-slate-200 dark:border-slate-700">
            <div className="flex gap-2">
              <input
                type="text"
                value={newItemName}
                onChange={(e) => setNewItemName(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && addItem()}
                placeholder="Add item..."
                className="flex-1 px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
              />
              <input
                type="number"
                value={newItemPrice}
                onChange={(e) => setNewItemPrice(e.target.value)}
                placeholder="Est. ₦"
                className="w-24 px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
              />
              <button
                onClick={addItem}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm font-medium transition-colors"
                aria-label="Add item"
              >
                Add
              </button>
            </div>
          </div>

          {activeList.items.length === 0 ? (
            <p className="p-6 text-center text-slate-500 dark:text-slate-400 text-sm">
              No items yet. Add your first item above.
            </p>
          ) : (
            <ul className="divide-y divide-slate-200 dark:divide-slate-700">
              {activeList.items.map((item) => (
                <li
                  key={item.id}
                  className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50 dark:hover:bg-slate-700/50"
                >
                  <input
                    type="checkbox"
                    checked={item.is_purchased}
                    onChange={() => toggleItem(activeList.id, item.id, item.is_purchased)}
                    className="h-5 w-5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <div className="flex-1 min-w-0">
                    <p
                      className={`text-sm font-medium ${
                        item.is_purchased
                          ? "line-through text-slate-400 dark:text-slate-500"
                          : "text-slate-900 dark:text-white"
                      }`}
                    >
                      {item.name}
                      <span className="text-slate-400 dark:text-slate-500 ml-2">
                        ×{item.quantity} {item.unit}
                      </span>
                    </p>
                    {item.estimated_price != null && (
                      <p className="text-xs text-slate-500 dark:text-slate-400 font-mono">
                        Est: {formatNgn(item.estimated_price)}
                        {item.actual_price != null && (
                          <span className="ml-2">
                            | Actual: {formatNgn(item.actual_price)}
                          </span>
                        )}
                      </p>
                    )}
                  </div>
                  <button
                    onClick={() => removeItem(activeList.id, item.id)}
                    className="p-1 text-slate-400 hover:text-red-500 transition-colors"
                    aria-label={`Remove ${item.name}`}
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      ) : (
        <p className="text-slate-500 dark:text-slate-400 text-sm">
          No grocery lists found. Create one to get started.
        </p>
      )}
    </div>
  );
}
