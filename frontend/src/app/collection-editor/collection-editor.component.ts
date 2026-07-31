import { Component, Input, OnChanges } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ProfileApiService } from '../profile-api.service';
import { FieldConfig, Item } from '../models';

@Component({
  selector: 'app-collection-editor',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './collection-editor.component.html',
  styleUrl: './collection-editor.component.css',
})
export class CollectionEditorComponent implements OnChanges {
  @Input() apiPath = '';
  @Input() title = '';
  @Input() fields: FieldConfig[] = [];

  items: Item[] = [];
  draft: Item = {};
  itemStatus: Record<string, string> = {};

  constructor(private api: ProfileApiService) {}

  ngOnChanges(): void {
    this.draft = this.emptyItem();
    this.reload();
  }

  private emptyItem(): Item {
    const item: Item = {};
    for (const field of this.fields) {
      item[field.key] = '';
    }
    return item;
  }

  reload(): void {
    this.api.list(this.apiPath).subscribe((items) => {
      this.items = items.map((item) => this.forDisplay(item));
    });
  }

  private forDisplay(item: Item): Item {
    const display: Item = { ...item };
    for (const field of this.fields) {
      if (field.type === 'tags') {
        const value = item[field.key];
        display[field.key] = Array.isArray(value) ? value.join(', ') : String(value ?? '');
      }
    }
    return display;
  }

  private toPayload(item: Item): Item {
    const payload: Item = { ...item };
    for (const field of this.fields) {
      if (field.type === 'tags') {
        const raw = payload[field.key];
        payload[field.key] = String(raw ?? '')
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean);
      }
    }
    return payload;
  }

  addItem(): void {
    this.api.create(this.apiPath, this.toPayload(this.draft)).subscribe({
      next: () => {
        this.draft = this.emptyItem();
        this.flashStatus('new', 'Added');
        this.reload();
      },
      error: () => this.flashStatus('new', 'Failed to add'),
    });
  }

  saveItem(item: Item): void {
    if (!item.id) return;
    const id = item.id;
    this.api.update(this.apiPath, id, this.toPayload(item)).subscribe({
      next: () => this.flashStatus(id, 'Saved'),
      error: () => this.flashStatus(id, 'Failed to save'),
    });
  }

  deleteItem(item: Item): void {
    if (!item.id) return;
    const id = item.id;
    this.api.delete(this.apiPath, id).subscribe({
      next: () => this.reload(),
      error: () => this.flashStatus(id, 'Failed to delete'),
    });
  }

  private flashStatus(id: string, message: string): void {
    this.itemStatus = { ...this.itemStatus, [id]: message };
    setTimeout(() => {
      const { [id]: _removed, ...rest } = this.itemStatus;
      this.itemStatus = rest;
    }, 2500);
  }
}
