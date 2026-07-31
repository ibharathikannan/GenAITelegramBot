export interface ContactInfo {
  email: string;
  phone: string;
}

export interface Profile {
  name: string;
  title: string;
  subtitle: string;
  location: string;
  tagline: string;
  contact: ContactInfo;
}

export interface Item {
  id?: string;
  [key: string]: unknown;
}

export interface FieldConfig {
  key: string;
  label: string;
  type: 'text' | 'textarea' | 'tags';
}
