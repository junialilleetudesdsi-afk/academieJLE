import type catalog from '../content/catalog.json';
import type processes from '../content/processes.json';
import type {Formation} from './formation-types';
export type Catalog=typeof catalog;
export type Question=Catalog['questions'][number];
export type Article=Catalog['articles'][number];
export type Flashcard=Question&{kind:string;answer:string};
export type AcademyContent={catalog:Catalog;flashcards:Flashcard[];formations:Formation[];processes:typeof processes};
