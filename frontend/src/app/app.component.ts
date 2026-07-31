import { Component, signal } from '@angular/core';
import { ProfileFormComponent } from './profile-form/profile-form.component';
import { CollectionEditorComponent } from './collection-editor/collection-editor.component';
import { FieldConfig } from './models';

type Tab = 'profile' | 'education' | 'skills' | 'services' | 'projects';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [ProfileFormComponent, CollectionEditorComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css',
})
export class AppComponent {
  activeTab = signal<Tab>('profile');

  readonly educationFields: FieldConfig[] = [
    { key: 'degree', label: 'Degree', type: 'text' },
    { key: 'institution', label: 'Institution', type: 'text' },
    { key: 'location', label: 'Location', type: 'text' },
    { key: 'description', label: 'Description', type: 'textarea' },
  ];

  readonly skillFields: FieldConfig[] = [
    { key: 'name', label: 'Name', type: 'text' },
    { key: 'category', label: 'Category', type: 'text' },
    { key: 'description', label: 'Description', type: 'textarea' },
  ];

  readonly serviceFields: FieldConfig[] = [
    { key: 'title', label: 'Title', type: 'text' },
    { key: 'description', label: 'Description', type: 'textarea' },
  ];

  readonly projectFields: FieldConfig[] = [
    { key: 'name', label: 'Name', type: 'text' },
    { key: 'description', label: 'Description', type: 'textarea' },
    { key: 'technologies', label: 'Technologies (comma-separated)', type: 'tags' },
    { key: 'link', label: 'Link', type: 'text' },
  ];

  setTab(tab: Tab): void {
    this.activeTab.set(tab);
  }
}
