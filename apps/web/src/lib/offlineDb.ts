import Dexie, { type Table } from "dexie";

export interface LocalReadingState {
  bookVersionId: string;
  lastPdfPage: number;
  updatedAt: number;
}

export interface LocalNoteRecord {
  id?: number;
  bookVersionId: string;
  pdfPage: number;
  noteText: string;
  selectedText?: string;
  createdAt: number;
}

class SmartBookOfflineDB extends Dexie {
  readingState!: Table<LocalReadingState, string>;
  localNotes!: Table<LocalNoteRecord, number>;

  constructor() {
    super("TLUSmartBookStudioDB");
    this.version(1).stores({
      readingState: "bookVersionId, updatedAt",
      localNotes: "++id, bookVersionId, pdfPage, createdAt",
    });
  }
}

export const offlineDb = new SmartBookOfflineDB();
