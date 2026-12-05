# Develop a web application for curation, management and access of Indigenous knowledge and history
## Description
Through the digitisation of an academic library's Indigenous collections, a web application is to be developed to provide public access to the content while balancing indigenous data sovereignty. In respect to the indigenous community, data sovereignty is to be achieved by providing a data governance feature-set to community elders and approved reviewers. Elders and approved reviewers can access the site to provide metadata to the library's collection and this metadata will serve the system to adhere to the principals of CARE.

The indeterminate volume of data and the indeterminate completeness of metadata has been taken into account in this design. Metadata can be broken up into types so that as data is added to the system, metadata can evolve without requiring a redesign of the database. For reviewers, metadata configured on their profiles will be matched to metadata available in articles. This will provide a way to involve many Elders (and other approved reviewers) across varying cultures and traditions to review their relevant articles.
## User stories
### Maintain privacy of collection articles until reviewed by relevant community Elders and approved reviewers
#### Story
As an Indigenous Elder I want sovereignty of my culture's stories and history because I want to maintain the traditions of my ancestors and treat them with the respect they deserve.
#### Acceptance criteria
- When an **article** is added to a **collection**, it is added without an **Article Review** and an **Article Approval** and therefore is not available to the public by default.
- Community elders and appropriate parties will have controls to provide **metadata** and dictate the level of visibility:
	- **User** access is determined by policies enabled on a **user group**; and
	- every **user** in the library will be associated to one **user group** therefore a **user group** can have many **users**.
- **User Groups** can be created and can have the following range of policies:
	- **Can Review Articles**:
		- Enables access to the *article review* page;
		- enables visibility of the **status** multi-select drop-down on *articles* page to filter by: **public**, **private**, **pending approval** and **pending review** statuses.
	- **Can Manage Articles**:
		- Enables access to navigate to the:
			- *add article* page;
			- *edit article* page;
			- enables visibility of *edit* and *approve* buttons on the *articles* page; and
			- enables visibility of the **status** multi-select drop-down on *articles* page to filter by: **public**, **private**, **pending approval** and **pending review** statuses.
		- *add article*/*edit article* pages, with fields:
			- **Attachment**: Add or update the attachment associated to the article.
			- **Title**: Add or update the title text that is visible with the attachment.
			- **Description**: Add or update the description text that is visible with the attachment.
			- **Metadata**: Add or update metadata values to the article.
			- **Public notes**: Add or update notes associated to the **article**. These notes are visible to the public.
			- **Private notes**: Add or update notes associated to the **article**. These notes are **not** visible to the public.
			- **Article Date**: Add or update the date associated to the article.
			- If **user group** **can manage articles** or **can review articles** then these fields are also visible: **Review notes** and **approval notes**.
		- *approve article* page, with fields:
			- **Attachment**, **title**, **description**, **public notes**, **private notes**: As per the *edit article* page. Read/write.
			- **Review notes**: Read only text field, provided by reviewer to finalize article.
			- **Metadata**: The metadata from the article, with the modifications applied on top by the reviewer. Read/write.
			- **Outcome**: The field defaults to the outcome provided by the reviewer. Read/write
			- **Approval date**: Automatically set to the current date/time.
			- **Approval notes**: Read/write field to add additional notes and justification for any changes.
			- A submit button to approve the article:
				- Any changes are updated on the article.
				- Metadata choices made on the approval page are updated on the article.
				- The default outcome is the reviewers outcome, the approval page can override or keep it as-is. The final outcome is used to decide if the article is public or private.
	- **Can Manage Users**:
		- Enables access to the *manage users* page.
		- *Manage users* page, with features to:
			- Invite new users;
			- reset password; and
			- navigate to the *edit users* page to edit details of selected user.
		- *User add*/*user edit* pages, with fields:
			- **User group**: Set the user group on a user that determines the policies for the **user**.
			- **Name**, **username** and **email address**.
			- **Metadata**: Used for reviewer to filter articles.
		- *Manage groups* page:
			- Listed in a table, with the group name, and a column for each policy: 
				- **can manage users**;
				- **can manage articles**; and 
				- **can review articles**.
			- Each row is a user group, you can edit the group names for each.
			- Each row has check boxes underneath each policy to enable/disable.
			- A save button at the bottom to submit group changes.
### Give access to the library's digitization team to add articles to collections
#### Story
As a prominent academic **library** we want to digitise and add our indigenous **collections** because we want to make it available for the **public** to view.
#### Acceptance criteria
- A **user** with **can manage articles** policy enabled will be able to login and add articles to a collection with the *add article* page. They can also: 
	- set a **title**;
	- set a **article date**;
	- set a **description**;
	- select a **collection**;
	- set any **public notes** and **private notes**; and
	- set **metadata**.
- When an article is added to a **collection**, it is added without an **Article Review** and an **Article Approval** and therefore is not available to the public by default. 
	- The article's status will be **pending review**.
	- The **added date** will be automatically set to the current date/time.
	- Only **users** with **user group** policies **can manage articles** and **can review articles** will be able to view these articles.
	- Only users with **user group** policies **can review articles** will be able to review these articles.
	- If an **Article Review** is linked and its outcome is to be private then it will not be visible to the public.
		- The article's status will be **pending approval**.
		- Only users within **user groups** with designated policies **can manage articles** and **can review articles** will be able to view articles in **pending approval**.
	- If an **Article Approval** and an **Article Review** is linked and its final outcome is to be public then it will be visible to the public
	- Only users with policy **can manage articles** can approve an **article review**.
### Give access to the library to add metadata to the articles
#### Story
As a **library** I would like to record metadata against **articles** so they can be filtered correctly because the metadata is what will help make the articles searchable and filterable for reviewers and public.
#### Acceptance criteria
- User accounts can be created by the library admin and a **user group** can be set to allow sufficient access to add/edit/remove metadata from articles.
- A user with this access will be able to search through all articles and modify the metadata
### Give control to the library to setup metadata types that can be associated with articles and users
#### Story
As a library I would like to administer the scope of metadata types that can be set against articles and users because I want to ensure articles are reviewed by relevant reviewers.
#### Acceptance criteria
- A user in a user group with the **can manage articles** policy enabled
### The public requires a page to search and view the articles
#### Story
As a patron of the library I would like to view the Indigenous collections that the library is digitizing.
#### Acceptance criteria
- The front page of the site displays and makes searchable articles that are available to the public.
- Without signing in the following buttons are visible on the *articles* page:
	- the **sign in** button;
	- the **collections** multi-select drop-down field;
	- the **metadata** (tags) multi-select drop-down field;
	- article cards, with article **thumbnail**, **title**, **description** and **metadata**; and
	- on each card a **view** button to direct the user to the *article view* page.
- **Status** multi-select drop-down is not visible.
- An article is visible if:
	- an article review is submitted;
	- an article approval is submitted; and
	- the final outcome of the approval is public.
- No **user** login is required to access publicly marked articles.
- The *article view* page, contains fields:
	- **Attachment**: The file associated with the article, could be a video, image or other document.
	- **Article Date**: The date the article has been dated.
	- **Added Date**: The date the article was added to the collection.
	- **Title**: The title of the article will be visible to all users.
	- **Description**: The description will be visible to all users.
	- **Public Notes**: Public notes is visible to all users.
	- **Private Notes**: Private notes are only visible to users with:
		- **can manage articles**; and
		- **can review articles** policies on the **user group** associated to the **user**.
	- **Metadata** (tags): Metadata associated with the article. Grouped by metadata type and comma separated if there is more than one value per group. Groups are alphabetical order. Values per group are alphabetical order.
- *Metadata edit* page:
	- Available with policy: **can manage articles**.
	- Contains a table:
		- each row is a metadata type; 
		- first column is the type name, with a text field to allow for renaming of a type; and 
		- the seconds column is a pill box field.
	 - The pill box field, is similar to a text field where each word becomes a pill, which represents an individual metadata value for the metadata type.
	 - A submit button on the bottom of the page to save changes.
	 - Adding a new metadata value will insert the value into the metadata table, linking to the metadata type.
	 - Removing an existing metadata value will remove the value from the metadata table only if no article reviews contain its usage. Article reviews must be immutable once submitted by the reviewer.
	 - Adding a new metadata type will add it to the metadata type table. Any values added to the type will be able to be associated to articles.
	 - Removing an existing metadata type is only allowed if none of the metadata values associated to the type are present in article reviews.
	 - Removing an existing metadata type or value will remove it from the **article metadata** and **user metadata**.
	 - An existing metadata type can be renamed.
- *Metadata edit* and *metadata view* views:
	- In *article view* and *articles* pages, a metadata view is shown for the article:
		- Grouped by metadata type, comma separated, alphabetical order.
		- Each metadata value, semi-colon separated, alphabetical order.
		- Example: "**Gender**: Male; Female, **Country:** Kaurna"
	- In *article edit*, *article approval* and *article review* pages, a metadata edit view is shown for the article/review:
		- Grouped by metadata type, alphabetical order.
		- Each metadata value in a flow layout, with check boxes, in alphabetical order.
		- Unchecked metadata values are not applied, checked ones are applied to the article.
### When articles are added to collections, default visibility to private
#### Story
As a library I would like to ensure added articles remain private until a review is done by a community elder because community elders will review articles before they are made available to the public
#### Acceptance criteria
 - Users that have the **Can Manage Articles** policy, when adding articles to a collection, the article's initial status is **pending review**.
 - When an article is added to a collection, it is added without an **Article Review** and an **Article Approval**, the **status** will be **pending review** and therefore is not available to the public by default.
- When the **Can Review Articles** policy is enabled on the user's **user group** it enables access to the *article review* view and controls.
	- On the main article page a user with this policy can view an article if:
		- the article is public; or
		- the article is **pending review** and the metadata matches the **user**'s profile metadata.
	- Articles are filtered by metadata types associated to the user's profile and the articles.
	- Visible buttons on the *articles* page for each article that will forward the user to an *article review* page.
		- Article review page will allow the reviewer to review the article **without modifying it directly**.
		- Reviewer can add review notes.
		- Reviewer can set an outcome: public or private.
		- The review date is automatically set to the current date/time.
		- The initial set of metadata from the article is displayed on the review page.
		- Article review page will have a text area for review notes, a drop down to select the outcome of public or private
		- Reviewer can propose a different set of metadata, each modification is recorded as a **Metadata amendment action**:
			- **Add**: Select new metadata values.
			- **Delete**: an existing metadata type present on the article.
			- To modify an existing, you would pair an **Add** with a **Delete** amendment.
		- The reviewer submits their review which is linked to the **article**, then the article's status changes to **pending approval**.
## Conceptual model
```mermaid
classDiagram

class Library {
	getUsers()
	getCollectionsFilteredByUserMetadata(user)
}

class Collection {
	+name
	addCollection()$
	removeCollection()$
	getPublicArticles()
	getAllArticles()
	getArticlesFilteredByUserMetadata(user)
	compareMetadata(user, article)
}

class Article {
	+added_date
	+article_date
	+title
	+description
	+publicNotes
	+privateNotes
	+fileAttachment
	getStatus()
	addArticle()$
	updateArticle()$
	removeArticle()$
	getMetadata()
	isPublic()
}

class ArticleReview {
	+reviewDate
	+reviewNotes
	+outcome
	submitArticleReview()$
	addMetadataAmendment(metadataAmendment)
	removeMetadataAmendment(metadataAmendment)
}

class ArticleApproval {
	+approvalDate
	+approvalNotes
	+finalOutcome
}

class ArticleReviewMetadataAmendment {
	+action
}

class User {
	+name
	+email
	+username
	-password
	addUser()$
	updateUser()$
	removeUser()$
	getUserGroup()
	login()
	logout()
	setPassword()
	getMetadata()
}

class UserGroup {
	+name
	+canReviewArticles
	+canManageArticles
	+canManageUsers
	addUserGroup()$
	removeUserGroup()$
	addUserToGroup(user)
}

class MetadataType {
	+name
	addMetaDataType()$
	updateMetaDataType()$
	removeMetaDataType()$
}

class Metadata {
	+value
	addMetadata()$
	updateMetadata()$
	removeMetadata()$
}

Library "1" *-- "0..*" Collection : has
Library "1" *-- "0..*" User : has
Library "1" *-- "0..*" UserGroup : has

Collection "1" *-- "0..*" Article : contains

User "1" *-- "0..*" Metadata : has
User "0..*" --> "1" UserGroup : group/grants
Article "1" *-- "0..*" Metadata : has

Metadata "0..*" --> "1" MetadataType : type
MetadataType "0..*" --* "1" Library : has

ArticleReview "0..1" --* "1" Article : review
ArticleReview "0..*" --> "1" User : reviewed by

ArticleReviewMetadataAmendment "1" *-- "1" Metadata : changes
ArticleReview "1" *-- "0..*" ArticleReviewMetadataAmendment : proposes

ArticleApproval "0..1" --* "1" Article : approve
ArticleApproval "0..*" --> "1" User : approved by
```
## Database design
```mermaid
classDiagram

class Collection {
	id PK
	name
}

class Article {
	id PK
	collection_id FK
	added_date
	article_date
	title
	description
	public_notes
	private_notes
	file_attachment
}

class ArticleReview {
	id PK
	article_id FK, UNIQUE
	reviewed_by FK
	review_date
	review_notes
	is_public
}

class ArticleReviewMetadata {
	article_review_id PK, FK
	metadata_id PK, FK
	action
}

class ArticleApproval {
	id PK
	article_id FK, UNIQUE
	approved_by FK
	approved_date
	approval_notes
	is_public
}

class User {
	id PK
	user_group_id FK
	name
	email
	username
	password_hash
}

class UserGroup {
	id PK
	name
	can_review_articles
	can_manage_articles
	can_manage_users
}

class MetadataType {
	id PK
	name
}

class ArticleMetadata {
	article_id PK, FK
	metadata_id PK, FK
}

class UserMetadata {
	user_id PK, FK
	metadata_id PK, FK
}

class Metadata {
	id PK
	metadata_type_id FK
	value
}

Collection "1" -- "*" Article

User "1" -- "*" UserMetadata
UserGroup "1" -- "*" User

Article "1" -- "*" ArticleMetadata

ArticleReview "0..1" -- "1" Article

ArticleApproval "0..1" -- "1" Article
ArticleApproval "*" -- "1" User

UserMetadata "*" -- "1" Metadata
ArticleMetadata "*" -- "1" Metadata
ArticleReviewMetadata "*" -- "1" Metadata

Metadata "*" -- "1" MetadataType

ArticleReview "*" -- "1" User
ArticleReview "1" -- "*" ArticleReviewMetadata
```
## Dataset
### Collection

| id  | name         |
| --- | ------------ |
| 1   | Collection A |
| 2   | Collection B |
| 3   | Collection C |

### Article

| id  | collection_id | added_date          | article_date | title                       | description                               | public_notes                         | private_notes                | file_attachment | status           |
| --- | ------------- | ------------------- | ------------ | --------------------------- | ----------------------------------------- | ------------------------------------ | ---------------------------- | --------------- | ---------------- |
| 1   | 1             | 2026-06-15          | 1965-03-12   | Canoe                       | This is a picture of a canoe              | Made from a tree                     |                              | img1.jpg        | pending_approval |
| 2   | 2             | 2026-06-20          | 1972-09-04   | Secret ceremony             | Something                                 |                                      | Should remain private        | img2.jpg        | private          |
| 3   | 3             | 2026-06-10          | 1988-11-21   | Artwork                     | This is some art                          | Drawn with paint                     |                              | img3.jpg        | public           |
| 4   | 1             | 2026-07-05 10:15:00 | 1978-06-19   | Basket weaving              | Traditional woven reed basket             | Woven from river reeds               |                              | img4.jpg        | public           |
| 5   | 2             | 2026-07-12 14:30:00 | 1981-02-08   | Restricted ledger           | Archival register with sensitive notes    |                                      | Restricted access only       | img5.jpg        | restricted       |
| 6   | 3             | 2026-07-20 09:00:00 | 1990-09-14   | Story map                   | Annotated regional map                    | Includes landmark annotations        |                              | img6.jpg        | review_requested |
| 7   | 1             | 2026-08-01 16:45:00 | 1975-11-03   | Stone tools                 | Flaked stone implements                   | Catalogued from field survey         |                              | img7.jpg        | pending_approval |
| 8   | 2             | 2026-08-10 11:20:00 | 1985-04-27   | Field diary                 | Handwritten notes from fieldwork          |                                      | Awaiting final privacy check | img8.jpg        | private          |
| 9   | 1             | 2026-08-15 08:30:00 | 1968-05-12   | Elder oral history audio    | Recorded interview sharing local history  | Audio transcript available           |                              | audio9.mp3      | public           |
| 10  | 2             | 2026-08-18 13:10:00 | 1979-10-22   | Ceremonial song recording   | Archival audio recording of song lines    |                                      | Elder permission required    | audio10.mp3     | restricted       |
| 11  | 3             | 2026-08-22 15:00:00 | 1954-07-09   | Mission correspondence      | Historical letters and archival pages     | Digitised archival manuscript        |                              | doc11.pdf       | public           |
| 12  | 1             | 2026-08-25 10:05:00 | 1995-03-30   | Bark painting               | Acrylic and ochre work on board           | Exhibited in regional gallery        |                              | img12.jpg       | public           |
| 13  | 2             | 2026-08-28 11:45:00 | 1983-12-01   | Carved coolamon             | Wooden carrying vessel from river country | Carved hardwood vessel               |                              | img13.jpg       | pending_approval |
| 14  | 3             | 2026-09-02 14:20:00 | 2001-08-17   | Wordlist and grammar notes  | Language preservation vocabulary sheet    | Includes phonetic pronunciations     |                              | doc14.pdf       | public           |
| 15  | 1             | 2026-09-05 16:00:00 | 1971-01-19   | River camp photograph       | Black-and-white photograph of river camp  | Archival silver gelatin print        |                              | img15.jpg       | review_requested |

### ArticleReview

| id  | article_id | reviewed_by | review_date         | review_notes                     | is_public |
| --- | ---------- | ----------- | ------------------- | -------------------------------- | --------- |
| 1   | 1          | 2           | 2026-11-01          | No notes                         | 1         |
| 2   | 3          | 2           | 2026-07-01          | Nice                             | 1         |
| 3   | 2          | 2           | 2026-07-01          | Shouldn't be available to public | 0         |
| 4   | 4          | 2           | 2026-07-10 12:00:00 | Approved for public display      | 1         |
| 5   | 5          | 2           | 2026-07-18 15:10:00 | Keep restricted                  | 0         |
| 6   | 7          | 2           | 2026-08-05 09:40:00 | Ready for admin approval         | 1         |
| 7   | 8          | 2           | 2026-08-14 13:25:00 | Private pending review           | 0         |
| 8   | 9          | 2           | 2026-08-16 09:00:00 | Clear for public access          | 1         |
| 9   | 10         | 2           | 2026-08-19 14:00:00 | Restricted cultural protocol     | 0         |
| 10  | 11         | 2           | 2026-08-23 11:30:00 | Verified historical record       | 1         |
| 11  | 12         | 2           | 2026-08-26 10:15:00 | Approved for public display      | 1         |
| 12  | 13         | 2           | 2026-08-29 15:45:00 | Awaiting final approval          | 1         |
| 13  | 14         | 2           | 2026-09-03 09:20:00 | Approved language resource       | 1         |

### ArticleReviewMetadata

| article_review_id | metadata_id | action |
| ----------------- | ----------- | ------ |
| 1                 | 2           | add    |
| 1                 | 3           | add    |
| 1                 | 1           | delete |
| 4                 | 1           | add    |
| 5                 | 2           | add    |
| 6                 | 5           | add    |
| 6                 | 2           | delete |
| 8                 | 5           | add    |
| 10                | 4           | add    |
| 12                | 1           | add    |

### ArticleApproval

| id  | article_id | approved_by | approved_date       | approval_notes                | is_public |
| --- | ---------- | ----------- | ------------------- | ----------------------------- | --------- |
| 1   | 3          | 1           | 2026-08-02          |                               | 1         |
| 2   | 2          | 1           | 2026-08-03          | Agreed                        | 0         |
| 3   | 4          | 1           | 2026-07-11 10:00:00 | Published to public view      | 1         |
| 4   | 5          | 1           | 2026-07-19 16:00:00 | Restricted access confirmed   | 0         |
| 5   | 9          | 1           | 2026-08-17 10:30:00 | Public audio enabled          | 1         |
| 6   | 10         | 1           | 2026-08-20 15:00:00 | Restricted status enforced    | 0         |
| 7   | 11         | 1           | 2026-08-24 12:00:00 | Public archival item approved | 1         |
| 8   | 12         | 1           | 2026-08-27 14:10:00 | Public display approved       | 1         |
| 9   | 14         | 1           | 2026-09-04 11:00:00 | Public language item approved | 1         |

### ArticleMetadata

| article_id | metadata_id |
| ---------- | ----------- |
| 1          | 1           |
| 1          | 4           |
| 1          | 5           |
| 2          | 4           |
| 2          | 1           |
| 3          | 4           |
| 3          | 5           |
| 3          | 3           |
| 3          | 2           |
| 3          | 1           |
| 4          | 2           |
| 4          | 5           |
| 5          | 1           |
| 5          | 3           |
| 5          | 4           |
| 6          | 3           |
| 6          | 4           |
| 6          | 5           |
| 7          | 1           |
| 7          | 2           |
| 7          | 4           |
| 8          | 2           |
| 8          | 5           |
| 9          | 1           |
| 9          | 4           |
| 10         | 2           |
| 10         | 5           |
| 11         | 1           |
| 11         | 3           |
| 12         | 2           |
| 12         | 4           |
| 12         | 5           |
| 13         | 3           |
| 13         | 4           |
| 14         | 1           |
| 14         | 2           |
| 14         | 5           |
| 15         | 3           |
| 15         | 4           |

### Metadata

| id  | metadata_type_id | value         |
| --- | ---------------- | ------------- |
| 1   | 1                | Kaurna        |
| 2   | 1                | Ngarrindjeri  |
| 3   | 1                | Adnyamathanha |
| 4   | 2                | Male          |
| 5   | 2                | Female        |

### MetadataType

| id  | name    |
| --- | ------- |
| 1   | Country |
| 2   | Gender  |

### User

| id  | user_group_id | name                        | email             | username | password_hash |
| --- | ------------- | --------------------------- | ----------------- | -------- | ------------- |
| 1   | 1             | Bob Blobson (Admin)         | bob@example.com   | bob      | scrypt:...    |
| 2   | 2             | Sue Suez (Reviewer)         | sue@example.com   | sue      | scrypt:...    |
| 3   | 3             | Barry Barriwicz (Digitizer) | barry@example.com | bimmy    | scrypt:...    |
| 4   | 4             | Jimmy Jimpson (Public)      | jimmy@example.com | jimmy    | scrypt:...    |

### UserGroup

| id  | name          | can_review_articles | can_manage_articles | can_manage_users | can_view_restricted | can_request_review |
| --- | ------------- | ------------------- | ------------------- | ---------------- | ------------------- | ------------------ |
| 1   | Library Admin | 0                   | 1                   | 1                | 1                   | 0                  |
| 2   | Reviewers     | 1                   | 0                   | 0                | 1                   | 0                  |
| 3   | Digitizers    | 0                   | 1                   | 0                | 0                   | 0                  |
| 4   | Public        | 0                   | 0                   | 0                | 0                   | 1                  |

### UserMetadata

| user_id | metadata_id |
| ------- | ----------- |
| 2       | 1           |
| 2       | 5           |
