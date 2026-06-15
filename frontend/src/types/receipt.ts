export interface Receipt {
  id: number;
  user_id: number;
  image_path: string;
  store_name: string | null;
  store_address: string | null;
  receipt_date: string | null;
  subtotal: number | null;
  tax: number | null;
  total: number | null;
  currency: string;
  ocr_confidence: number | null;
  status: "pending" | "processing" | "completed" | "failed";
  created_at: string;
  updated_at: string;
}

export interface ReceiptItem {
  id: number;
  receipt_id: number;
  name: string;
  quantity: number;
  unit_price: number | null;
  total_price: number | null;
  category_id: number | null;
  is_grocery: boolean;
}

export interface ReceiptDetail extends Receipt {
  items: ReceiptItem[];
}

export interface ReceiptUpdate {
  store_name?: string;
  store_address?: string;
  receipt_date?: string;
  subtotal?: number;
  tax?: number;
  total?: number;
  currency?: string;
  ocr_confidence?: number;
  ocr_raw_text?: string;
  status?: "pending" | "processing" | "completed" | "failed";
}

export interface ReceiptUploadResponse {
  id: number;
  status: string;
  message: string;
}
